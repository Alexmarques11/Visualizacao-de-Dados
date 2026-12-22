"""
grafo.py — Grafo LangGraph

Fase 1:  gerar -> executar -> verificar cores -> auditar -> (corrigir)
Fase 2:  analisar pedido + escolher geometria -> gerar -> executar
         -> verificar geometria -> verificar cores -> auditar -> (corrigir)
"""

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import TypedDict

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import END, START, StateGraph

from .agente_cor import criar_agente_cor
from .auditoria_cor import auditar_cor
from .geometria import criar_analisador, escolher_geometria, instrucao, verificar_geometria

ROOT = Path(__file__).resolve().parents[2]
MAX_TENTATIVAS = 3


#Estado partilhado entre os nós
class Estado(TypedDict, total=False):
    pedido: str            #o que o utilizador quer ver
    perfil: dict           #perfil do dataset 
    perfil_txt: str        #o mesmo perfil, em texto, para o prompt
    dados: str             #caminho do CSV
    figura: str            #caminho onde guardar a figura
    codigo: str            #código gerado na última tentativa
    erro: str              #erro de execução (vazio se correu bem)
    verificacao: dict      #resposta do agente de cor (mapeamentos, problemas)
    problemas: list[str]   #problemas do agente + da auditoria por regras
    tentativas: int
    aprovado: bool
    analise: dict          #Fase 2: colunas e tarefa encontradas no pedido
    geometria: str         #Fase 2: gráfico escolhido (ex.: "dot_plot")
    motivo: str            #Fase 2: porque foi escolhido
    problemas_geometria: list[str]  #Fase 2: o código não usou a geometria escolhida
    historico: list[dict]  #registo de todas as tentativas (para o relatório)

# Cadeia LangChain do gerador:  prompt, LLM e texto
PROMPT_SISTEMA = """És um especialista em visualização de dados que segue o livro
"Fundamentals of Data Visualization" de Claus O. Wilke.
Escreves scripts Python com pandas, matplotlib e seaborn
(e squarify ou statsmodels quando for preciso um treemap ou um mosaic plot).

Regras obrigatórias do código:
- Lê os dados com: df = pd.read_csv(DADOS, parse_dates=["Date"])
- Guarda a figura com: plt.savefig(FIGURA, dpi=200, bbox_inches="tight")
- As variáveis DADOS e FIGURA já existem; não as redefinas.
- Não uses plt.show().
- Títulos, eixos e legendas em português.
- Escolhe a paleta de cor de acordo com o tipo de dados:
  qualitativa para categorias, sequencial para quantidades,
  divergente apenas para valores com um ponto neutro (centrada nele).
- Responde APENAS com o código, dentro de um bloco ```python```."""

PROMPT_UTILIZADOR = """Colunas disponíveis no dataset (I Liga 2025/26, um jogo por linha):
{perfil}

Pedido: {pedido}
{geometria}{feedback}"""

PROMPT_FEEDBACK = """
A tua tentativa anterior foi rejeitada.

Código anterior:
```python
{codigo}
```

Problemas a corrigir:
{problemas}

Reescreve o código completo corrigindo TODOS os problemas acima.
Estas correções têm prioridade sobre o pedido original."""


def criar_llm():
    """Cria o modelo Gemini a partir das variáveis do ficheiro .env."""
    from dotenv import load_dotenv
    from langchain_google_genai import ChatGoogleGenerativeAI

    load_dotenv(ROOT / ".env")
    return ChatGoogleGenerativeAI(
        model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
        temperature=0.2,
        max_retries=3,
    )


def extrair_codigo(resposta: str) -> str:
    """Tira o código de dentro do bloco ```python ... ```."""
    m = re.search(r"```(?:python)?\s*\n(.*?)```", resposta, re.DOTALL)
    return (m.group(1) if m else resposta).strip()


def texto_geometria(estado) -> str:
    """Frase com a geometria escolhida, para o prompt do gerador (vazia na Fase 1)."""
    g = estado.get("geometria", "")
    if not g or g == "livre":
        return ""
    return (f"\nGeometria obrigatória: {instrucao(g)}.\n"
            f"Motivo: {estado.get('motivo', '')}\n")


#Nós do grafo
def criar_grafo(llm, llm_cor=None, com_geometria=False):
    """
    llm           : modelo do gerador de código.
    llm_cor       : modelo do agente de cor (por omissão, o mesmo). Tem de aceitar imagens.
    com_geometria : True na Fase 2, o grafo escolhe sozinho o tipo de gráfico.
    """
    verificar_cores_llm = criar_agente_cor(llm_cor or llm)
    analisar_pedido = criar_analisador(llm)
    prompt = ChatPromptTemplate.from_messages(
        [("system", PROMPT_SISTEMA), ("human", PROMPT_UTILIZADOR)])
    cadeia_gerador = prompt | llm | StrOutputParser()

    #Fase 2: lê o pedido e escolhe a geometria pela cardinalidade
    def analisar(estado: Estado) -> Estado:
        a = analisar_pedido(estado["pedido"], estado["perfil"], estado["perfil_txt"])
        g = escolher_geometria(a["colunas"], a["tarefa"], estado["perfil"])
        print(f"  [analisar] colunas={a['colunas']} tarefa={a['tarefa']}")
        print(f"  [escolher_geometria] {g['geometria']}: {g['motivo']}")
        return {"analise": a, "geometria": g["geometria"], "motivo": g["motivo"]}

    def gerar(estado: Estado) -> Estado:
        tentativa = estado.get("tentativas", 0) + 1
        print(f"  [gerar] tentativa {tentativa}")

        feedback = ""
        if estado.get("codigo"):                      #houve tentativa anterior
            lista = ([f"- Erro de execução: {estado['erro']}"] if estado.get("erro")
                     else [f"- {p}" for p in estado.get("problemas", [])])
            feedback = PROMPT_FEEDBACK.format(
                codigo=estado["codigo"], problemas="\n".join(lista))

        try:
            resposta = cadeia_gerador.invoke({
                "perfil": estado["perfil_txt"],
                "pedido": estado["pedido"],
                "geometria": texto_geometria(estado),
                "feedback": feedback,
            })
            codigo = extrair_codigo(resposta)
        except Exception as e:                        #erro da API do Gemini
            codigo = ""
            print(f"  [gerar] erro do LLM: {e}")

        return {"codigo": codigo, "tentativas": tentativa, "erro": "",
                "problemas_geometria": [],
                "verificacao": {}, "problemas": [], "aprovado": False}

    def executar(estado: Estado) -> Estado:
        if not estado["codigo"]:
            return {"erro": "O LLM não devolveu código."}

        cabecalho = (
            "import matplotlib\nmatplotlib.use('Agg')\n"
            f"DADOS = r'{estado['dados']}'\nFIGURA = r'{estado['figura']}'\n"
        )
        Path(estado["figura"]).unlink(missing_ok=True)

        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False,
                                         encoding="utf-8") as f:
            f.write(cabecalho + estado["codigo"])
            script = f.name
        try:
            r = subprocess.run([sys.executable, script], capture_output=True,
                               text=True, timeout=60, cwd=ROOT)
            if r.returncode != 0:
                ultima = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else "erro"
                erro = f"{ultima}\n{r.stderr[-1500:]}"
            elif not Path(estado["figura"]).exists():
                erro = "O script correu mas não guardou a figura em FIGURA."
            else:
                erro = ""
        except subprocess.TimeoutExpired:
            erro = "O script demorou mais de 60 segundos."
        finally:
            os.unlink(script)

        print(f"  [executar] {'ok' if not erro else 'ERRO: ' + erro.splitlines()[0]}")
        return {"erro": erro}

    #Fase 2: o código usou a geometria escolhida?
    def verificar_geo(estado: Estado) -> Estado:
        problemas = verificar_geometria(estado["codigo"], estado.get("geometria", ""))
        if estado.get("geometria"):
            print(f"  [verificar_geometria] {'ok' if not problemas else 'NÃO usou ' + estado['geometria']}")
        return {"problemas_geometria": problemas}

    def verificar_cores(estado: Estado) -> Estado:
        v = verificar_cores_llm(estado["codigo"], estado["perfil_txt"], estado["figura"])
        if v["erro"]:
            print(f"  [verificar_cores] agente indisponível, segue só com as regras: {v['erro']}")
        else:
            estado_txt = "adequado" if v["adequado"] else f"{len(v['problemas'])} problema(s)"
            print(f"  [verificar_cores] {estado_txt}")
            for m in v["mapeamentos"]:
                print(f"      {m['coluna']}: {m['paleta']} ({m['tipo_paleta']})")
        return {"verificacao": v}

    def auditar(estado: Estado) -> Estado:
        v = estado.get("verificacao", {})
        #Classificação do agente, usada para paletas que as regras não reconhecem
        classificacao = {m["coluna"]: m["tipo_paleta"]
                         for m in v.get("mapeamentos", []) if m["coluna"]}
        regras = auditar_cor(estado["codigo"], estado["perfil"], classificacao)
        agente = [f"[Agente de cor] {p}" for p in v.get("problemas", [])]
        problemas = estado.get("problemas_geometria", []) + agente + regras

        print(f"  [auditar] {'aprovado' if not problemas else f'{len(problemas)} problema(s)'}")
        for p in problemas:
            print(f"      {p}")
        return {"problemas": problemas, "aprovado": not problemas}

    def registar(estado: Estado) -> Estado:
        """Guarda a tentativa no histórico (corre depois de executar/auditar)."""
        historico = estado.get("historico", []) + [{
            "tentativa": estado["tentativas"],
            "codigo": estado["codigo"],
            "erro": estado.get("erro", ""),
            "verificacao": estado.get("verificacao", {}),
            "geometria": estado.get("geometria", ""),
            "problemas": estado.get("problemas", []),
            "aprovado": estado.get("aprovado", False),
        }]
        return {"historico": historico}

    #Decisões arestas condicionais
    def depois_de_executar(estado: Estado) -> str:
        return "registar" if estado["erro"] else "verificar_geometria"

    def depois_de_registar(estado: Estado) -> str:
        if estado.get("aprovado"):
            return "fim"
        if estado["tentativas"] >= MAX_TENTATIVAS:
            print(f"  [fim] tentativas esgotadas ({MAX_TENTATIVAS})")
            return "fim"
        return "gerar"

    #Montagem do grafo
    g = StateGraph(Estado)
    g.add_node("analisar", analisar)
    g.add_node("gerar", gerar)
    g.add_node("executar", executar)
    g.add_node("verificar_geometria", verificar_geo)
    g.add_node("verificar_cores", verificar_cores)
    g.add_node("auditar", auditar)
    g.add_node("registar", registar)

    #Fase 2 começa por analisar o pedido; Fase 1 vai direto ao gerador
    if com_geometria:
        g.add_edge(START, "analisar")
        g.add_edge("analisar", "gerar")
    else:
        g.add_edge(START, "gerar")
    g.add_edge("gerar", "executar")
    g.add_conditional_edges("executar", depois_de_executar,
                            {"verificar_geometria": "verificar_geometria", "registar": "registar"})
    g.add_edge("verificar_geometria", "verificar_cores")
    g.add_edge("verificar_cores", "auditar")
    g.add_edge("auditar", "registar")
    g.add_conditional_edges("registar", depois_de_registar,
                            {"gerar": "gerar", "fim": END})
    return g.compile()
