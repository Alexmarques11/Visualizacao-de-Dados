"""
geometria.py — Escolha autónoma da geometria (Parte I, Fase 2)

Três passos:
  1. analisar_pedido   : o Gemini lê o pedido e diz que colunas usa e qual é a tarefa
                         (contar, comparar valores, distribuição, proporções, relação)
  2. escolher_geometria: regras fixas escolhem o gráfico com base no TIPO e na
                         CARDINALIDADE das colunas (Wilke, caps. 6 a 11)
  3. verificar_geometria: confirma, pelo código gerado, que o gráfico escolhido foi usado
"""

import ast
import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser

TAREFAS = {"contagem", "comparar_valores", "distribuicao", "proporcoes", "relacao"}

# Limites de cardinalidade (fáceis de ajustar)
MAX_BARRAS = 8          # até 8 categorias, barras; acima disso, dot plot
MAX_GRUPOS_DENSIDADE = 4  # até 4 grupos, curvas de densidade sobrepostas
MAX_GRUPOS_VIOLINO = 8  # até 8 grupos, violin; acima disso, boxplot
MAX_CELULAS_BARRAS = 40  # mais combinações do que isto, heatmap
MAX_CELULAS_MOSAICO = 12  # até 12 combinações, mosaic; acima disso, treemap


# 1. Analisar o pedido (Gemini)
PROMPT_ANALISE = """Analisas pedidos de gráficos sobre um dataset de futebol.
Diz que colunas do dataset o pedido usa e qual é a tarefa. NÃO escolhas o tipo de gráfico.

Tarefas possíveis:
- contagem: contar quantos casos há em cada categoria
- comparar_valores: comparar um total ou média entre categorias
- distribuicao: ver como se distribuem os valores de uma variável (ou comparar distribuições entre grupos)
- proporcoes: ver como um todo se reparte em partes (ex.: resultados dentro de cada equipa)
- relacao: ver a relação entre duas variáveis quantitativas

Responde APENAS com JSON:
{"colunas": ["<coluna>", ...], "tarefa": "<tarefa>"}"""


def _colunas_no_texto(pedido: str, perfil: dict) -> list[str]:
    """Plano B: procura no texto os nomes das colunas que existem no dataset."""
    return [c for c in perfil if re.search(rf"\b{re.escape(c)}\b", pedido)]


def _tarefa_no_texto(pedido: str) -> str:
    """Plano B: adivinha a tarefa pelas palavras do pedido."""
    t = pedido.lower()
    if "distribu" in t:
        return "distribuicao"
    if "repart" in t or "propor" in t:
        return "proporcoes"
    if "quantos" in t or "quantas" in t or "conta" in t:
        return "contagem"
    if "relação" in t or "relacao" in t:
        return "relacao"
    return "comparar_valores"


def criar_analisador(llm):
    """Devolve a função analisar(pedido, perfil, perfil_txt) -> dict."""
    parser = JsonOutputParser()

    def analisar(pedido: str, perfil: dict, perfil_txt: str) -> dict:
        mensagens = [SystemMessage(PROMPT_ANALISE),
                     HumanMessage(f"Colunas do dataset:\n{perfil_txt}\n\nPedido: {pedido}")]
        try:
            r = parser.parse(llm.invoke(mensagens).text)
            colunas = [c for c in r.get("colunas", []) if c in perfil]  # só colunas que existem
            tarefa = r.get("tarefa") if r.get("tarefa") in TAREFAS else None
            erro = ""
        except Exception as e:
            colunas, tarefa, erro = [], None, f"{type(e).__name__}: {e}"

        # Se o Gemini falhar, usa as colunas e as palavras escritas no pedido
        if not colunas:
            colunas = _colunas_no_texto(pedido, perfil)
        if not tarefa:
            tarefa = _tarefa_no_texto(pedido)
        return {"colunas": colunas, "tarefa": tarefa, "erro": erro}

    return analisar


# 2. Escolher a geometria (regras)
def escolher_geometria(colunas: list[str], tarefa: str | None, perfil: dict) -> dict:
    """Escolhe o gráfico pelo tipo e cardinalidade das colunas. Devolve {geometria, motivo}."""
    cat = [c for c in colunas if perfil[c]["tipo"] == "categórica"]
    qua = [c for c in colunas if perfil[c]["tipo"] == "quantitativa"]
    n = {c: perfil[c]["n_unicos"] for c in cat}

    # Uma variável quantitativa sozinha: distribuição
    if len(qua) == 1 and not cat:
        return {"geometria": "histograma_densidade",
                "motivo": f"Uma variável quantitativa ({qua[0]}): histograma com curva de densidade."}

    # Duas quantitativas: relação
    if len(qua) >= 2 and not cat:
        return {"geometria": "dispersao",
                "motivo": f"Duas variáveis quantitativas ({qua[0]}, {qua[1]}): gráfico de dispersão."}

    # Uma categórica (contar ou comparar um valor por categoria)
    if len(cat) == 1 and tarefa != "distribuicao":
        k = n[cat[0]]
        if k <= MAX_BARRAS:
            return {"geometria": "barras",
                    "motivo": f"{cat[0]} tem {k} categorias (≤ {MAX_BARRAS}): gráfico de barras."}
        return {"geometria": "dot_plot",
                "motivo": f"{cat[0]} tem {k} categorias (> {MAX_BARRAS}): barras ficariam "
                          "pesadas, por isso dot plot ordenado."}

    # Uma categórica + uma quantitativa, a comparar distribuições
    if len(cat) == 1 and qua:
        k = n[cat[0]]
        if k <= MAX_GRUPOS_DENSIDADE:
            return {"geometria": "densidades",
                    "motivo": f"{cat[0]} tem {k} grupos (≤ {MAX_GRUPOS_DENSIDADE}): "
                              "curvas de densidade sobrepostas."}
        if k <= MAX_GRUPOS_VIOLINO:
            return {"geometria": "violino",
                    "motivo": f"{cat[0]} tem {k} grupos (≤ {MAX_GRUPOS_VIOLINO}): violin plot."}
        return {"geometria": "boxplot",
                "motivo": f"{cat[0]} tem {k} grupos (> {MAX_GRUPOS_VIOLINO}): boxplot "
                          "ordenado, que continua legível com muitos grupos."}

    # Duas categóricas
    if len(cat) >= 2:
        cat = sorted(cat, key=lambda c: -n[c])[:2]   # a com mais categorias fica por fora
        celulas = n[cat[0]] * n[cat[1]]
        if tarefa == "proporcoes" and not qua:
            if celulas <= MAX_CELULAS_MOSAICO:
                return {"geometria": "mosaico",
                        "motivo": f"Proporções de {cat[0]} × {cat[1]} ({celulas} combinações): mosaic plot."}
            return {"geometria": "treemap",
                    "motivo": f"Proporções aninhadas de {cat[0]} → {cat[1]} ({celulas} "
                              f"combinações, > {MAX_CELULAS_MOSAICO}): treemap."}
        if celulas > MAX_CELULAS_BARRAS:
            return {"geometria": "heatmap",
                    "motivo": f"{cat[0]} × {cat[1]} dá {celulas} combinações "
                              f"(> {MAX_CELULAS_BARRAS}): demasiadas para barras, por isso heatmap."}
        return {"geometria": "barras_agrupadas",
                "motivo": f"{cat[0]} × {cat[1]} dá {celulas} combinações: barras agrupadas."}

    return {"geometria": "livre", "motivo": "Não foi possível decidir: o gerador escolhe."}


# Instrução para o gerador e funções aceites em cada geometria
INSTRUCOES = {
    "barras": "um gráfico de barras (sns.barplot, sns.countplot ou plt.bar), com barras a começar em zero",
    "dot_plot": "um dot plot ordenado: um ponto por categoria (sns.stripplot, sns.pointplot ou "
                "plt.scatter/plt.plot com marcadores), categorias ordenadas pelo valor. NÃO uses barras",
    "heatmap": "um heatmap (sns.heatmap) com as duas variáveis categóricas nos eixos",
    "histograma_densidade": "um histograma com curva de densidade (sns.histplot com kde=True)",
    "densidades": "curvas de densidade sobrepostas, uma por grupo (sns.kdeplot com hue)",
    "violino": "um violin plot por grupo (sns.violinplot)",
    "boxplot": "um boxplot por grupo (sns.boxplot), com os grupos ordenados pela mediana",
    "treemap": "um treemap (squarify.plot) com a hierarquia da primeira para a segunda variável",
    "mosaico": "um mosaic plot (statsmodels.graphics.mosaicplot.mosaic)",
    "barras_agrupadas": "barras agrupadas (sns.barplot ou sns.countplot com hue)",
    "dispersao": "um gráfico de dispersão (sns.scatterplot ou plt.scatter)",
}

ACEITES = {
    "barras": {"barplot", "countplot", "bar", "barh"},
    "dot_plot": {"stripplot", "pointplot", "scatter", "scatterplot", "plot", "hlines"},
    "heatmap": {"heatmap", "imshow", "pcolormesh"},
    "histograma_densidade": {"histplot", "hist"},
    "densidades": {"kdeplot"},
    "violino": {"violinplot"},
    "boxplot": {"boxplot"},
    "treemap": {"plot"},          # squarify.plot
    "mosaico": {"mosaic"},
    "barras_agrupadas": {"barplot", "countplot", "bar"},
    "dispersao": {"scatter", "scatterplot", "regplot"},
}

PROIBIDAS = {"dot_plot": {"barplot", "countplot", "bar", "barh"}}


def instrucao(geometria: str) -> str:
    """Frase a acrescentar ao prompt do gerador."""
    return INSTRUCOES.get(geometria, "")


# 3. Verificar a geometria (lê o código)
def _funcoes_chamadas(codigo: str) -> set[str]:
    """Nomes de todas as funções chamadas no código (ex.: 'barplot', 'heatmap')."""
    nomes = set()
    for no in ast.walk(ast.parse(codigo)):
        if isinstance(no, ast.Call):
            f = no.func
            nomes.add(f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", ""))
    return nomes


def _tem_kde(codigo: str) -> bool:
    """Confirma se há uma curva de densidade (kdeplot ou kde=True)."""
    for no in ast.walk(ast.parse(codigo)):
        if isinstance(no, ast.Call):
            nome = no.func.attr if isinstance(no.func, ast.Attribute) else getattr(no.func, "id", "")
            if nome == "kdeplot":
                return True
            if any(k.arg == "kde" and isinstance(k.value, ast.Constant) and k.value.value
                   for k in no.keywords):
                return True
    return False


def verificar_geometria(codigo: str, geometria: str) -> list[str]:
    """Devolve os problemas encontrados (lista vazia = o código usa a geometria pedida)."""
    if geometria not in ACEITES:
        return []
    try:
        usadas = _funcoes_chamadas(codigo)
    except SyntaxError:
        return []          # o erro de sintaxe já é apanhado na execução

    problemas = []
    if not usadas & ACEITES[geometria]:
        problemas.append(f"[Geometria] Foi decidido usar {instrucao(geometria)}, "
                         f"mas o código não usa nenhuma destas funções: "
                         f"{', '.join(sorted(ACEITES[geometria]))}.")
    if usadas & PROIBIDAS.get(geometria, set()):
        problemas.append(f"[Geometria] Foi decidido um {geometria.replace('_', ' ')}, mas o "
                         f"código usa barras ({', '.join(sorted(usadas & PROIBIDAS[geometria]))}). "
                         "Substitui as barras por pontos.")
    if geometria == "histograma_densidade" and not _tem_kde(codigo):
        problemas.append("[Geometria] Falta a curva de densidade: usa sns.histplot(..., kde=True) "
                         "ou acrescenta sns.kdeplot.")
    if geometria == "treemap" and "squarify" not in codigo:
        problemas.append("[Geometria] Foi decidido um treemap: usa squarify.plot.")
    return problemas
