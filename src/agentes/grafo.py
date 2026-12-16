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

from .auditoria_cor import auditar_cor

ROOT = Path(__file__).resolve().parents[2]
MAX_TENTATIVAS = 3


# Estado partilhado entre os nós

class Estado(TypedDict, total=False):
    pedido: str            # o que o utilizador quer ver
    perfil: dict           # perfil do dataset (tipos, cardinalidade...)
    perfil_txt: str        # o mesmo perfil, em texto, para o prompt
    dados: str             # caminho do CSV
    figura: str            # caminho onde guardar a figura
    codigo: str            # código gerado na última tentativa
    erro: str              # erro de execução (vazio se correu bem)
    problemas: list[str]   # problemas encontrados pela auditoria
    tentativas: int
    aprovado: bool
    historico: list[dict]  # registo de todas as tentativas


# Cadeia LangChain do gerador:  prompt | LLM | texto
PROMPT_SISTEMA = """És um especialista em visualização de dados que segue o livro
"Fundamentals of Data Visualization" de Claus O. Wilke.
Escreves scripts Python com pandas, matplotlib e seaborn.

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
{feedback}"""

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


# Nós do grafo
def criar_grafo(llm):
    prompt = ChatPromptTemplate.from_messages(
        [("system", PROMPT_SISTEMA), ("human", PROMPT_UTILIZADOR)])
    cadeia_gerador = prompt | llm | StrOutputParser()

    def gerar(estado: Estado) -> Estado:
        tentativa = estado.get("tentativas", 0) + 1
        print(f"  [gerar] tentativa {tentativa}")

        feedback = ""
        if estado.get("codigo"):                      # houve tentativa anterior
            lista = ([f"- Erro de execução: {estado['erro']}"] if estado.get("erro")
                     else [f"- {p}" for p in estado.get("problemas", [])])
            feedback = PROMPT_FEEDBACK.format(
                codigo=estado["codigo"], problemas="\n".join(lista))

        try:
            resposta = cadeia_gerador.invoke({
                "perfil": estado["perfil_txt"],
                "pedido": estado["pedido"],
                "feedback": feedback,
            })
            codigo = extrair_codigo(resposta)
        except Exception as e:                        # erro da API do Gemini
            codigo = ""
            print(f"  [gerar] erro do LLM: {e}")

        return {"codigo": codigo, "tentativas": tentativa,
                "erro": "", "problemas": [], "aprovado": False}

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

    def auditar(estado: Estado) -> Estado:
        problemas = auditar_cor(estado["codigo"], estado["perfil"])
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
            "problemas": estado.get("problemas", []),
            "aprovado": estado.get("aprovado", False),
        }]
        return {"historico": historico}

    # Decisões (arestas condicionais) 
    def depois_de_executar(estado: Estado) -> str:
        return "registar" if estado["erro"] else "auditar"

    def depois_de_registar(estado: Estado) -> str:
        if estado.get("aprovado"):
            return "fim"
        if estado["tentativas"] >= MAX_TENTATIVAS:
            print(f"  [fim] tentativas esgotadas ({MAX_TENTATIVAS})")
            return "fim"
        return "gerar"

    # Montagem do grafo 
    g = StateGraph(Estado)
    g.add_node("gerar", gerar)
    g.add_node("executar", executar)
    g.add_node("auditar", auditar)
    g.add_node("registar", registar)

    g.add_edge(START, "gerar")
    g.add_edge("gerar", "executar")
    g.add_conditional_edges("executar", depois_de_executar,
                            {"auditar": "auditar", "registar": "registar"})
    g.add_edge("auditar", "registar")
    g.add_conditional_edges("registar", depois_de_registar,
                            {"gerar": "gerar", "fim": END})
    return g.compile()
