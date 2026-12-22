"""
auditoria_cor.py — Nó de auditoria das escalas de cor (Parte I, Fase 1)

Inspeciona o CÓDIGO gerado (sem o executar), através da árvore sintática
do Python (módulo ast), e verifica se as paletas de cor são adequadas
à natureza dos dados, segundo Wilke, cap. 4:

  R1  Paletas arco-íris (jet, rainbow, hsv...) são proibidas.
  R2  Variável categórica  -> paleta qualitativa.
  R3  Variável contínua    -> paleta sequencial ou divergente.
  R4  Paleta divergente    -> só para dados com um ponto neutro (ex.: 0),
                              e tem de estar centrada nesse ponto (center=0).
  R5  Paleta qualitativa   -> no máximo 8 categorias distintas.

Devolve uma lista de problemas (vazia = código aprovado).

Quando a paleta não é reconhecida pelo nome, usa a classificação dada pelo agente de cor
(agente_cor.py), que corre antes deste nó.
"""

import ast

#Classificação das paletas mais comuns
QUALITATIVAS = {
    "deep", "muted", "pastel", "bright", "dark", "colorblind",
    "set1", "set2", "set3", "pastel1", "pastel2", "paired", "accent", "dark2",
    "tab10", "tab20", "tab20b", "tab20c", "husl", "hls",
}
SEQUENCIAIS = {
    "viridis", "plasma", "inferno", "magma", "cividis", "rocket", "mako",
    "flare", "crest", "blues", "greens", "reds", "oranges", "purples", "greys",
    "ylorrd", "ylorbr", "ylgnbu", "ylgn", "bugn", "bupu", "gnbu", "orrd",
    "pubu", "pubugn", "purd", "rdpu",
}
DIVERGENTES = {
    "rdbu", "coolwarm", "bwr", "seismic", "piyg", "prgn", "brbg", "puor",
    "rdgy", "rdylbu", "rdylgn", "spectral", "vlag", "icefire",
}
ARCO_IRIS = {"jet", "rainbow", "hsv", "gist_rainbow", "nipy_spectral", "turbo"}

MAX_CATEGORIAS = 8


def classificar_paleta(nome: str) -> str:
    """Devolve 'qualitativa', 'sequencial', 'divergente', 'arco-íris' ou 'desconhecida'."""
    n = nome.lower().removesuffix("_r").removesuffix("_d")
    if n in ARCO_IRIS:
        return "arco-íris"
    if n in QUALITATIVAS:
        return "qualitativa"
    if n in SEQUENCIAIS or n.startswith("light:") or n.startswith("dark:"):
        return "sequencial"
    if n in DIVERGENTES:
        return "divergente"
    return "desconhecida"


#Extração de informação do código
def _texto(no) -> str | None:
    """Se o nó for uma string literal, devolve-a."""
    if isinstance(no, ast.Constant) and isinstance(no.value, str):
        return no.value
    return None


def _coluna(no) -> str | None:
    """Reconhece 'col' ou df['col'] e devolve o nome da coluna."""
    if (t := _texto(no)) is not None:
        return t
    if isinstance(no, ast.Subscript):
        return _texto(no.slice)
    return None


def extrair_usos_de_cor(codigo: str) -> list[dict]:
    """
    Procura todas as chamadas a funções com argumentos de cor
    (hue, palette, cmap, c, center, norm) e devolve o que encontrou.
    """
    arvore = ast.parse(codigo)

    #Colunas usadas como 'values' em pivot/pivot_table (para os heatmaps)
    colunas_pivot = []
    for no in ast.walk(arvore):
        if isinstance(no, ast.Call):
            for kw in no.keywords:
                if kw.arg == "values" and (c := _coluna(kw.value)):
                    colunas_pivot.append(c)

    usos = []
    for no in ast.walk(arvore):
        if not isinstance(no, ast.Call):
            continue
        kws = {kw.arg: kw.value for kw in no.keywords if kw.arg}
        if not ({"hue", "palette", "cmap", "c"} & kws.keys()):
            continue

        funcao = ast.unparse(no.func)
        uso = {"funcao": funcao, "linha": no.lineno,
               "coluna_cor": None, "paleta": None,
               "paleta_lista": False, "centrada": False}

        #Que coluna está a ser mapeada na cor
        if "hue" in kws:
            uso["coluna_cor"] = _coluna(kws["hue"])
        elif "c" in kws:
            uso["coluna_cor"] = _coluna(kws["c"])
        elif "heatmap" in funcao or "imshow" in funcao or "pcolormesh" in funcao:
            uso["coluna_cor"] = colunas_pivot[-1] if colunas_pivot else None

        #Que paleta foi usada
        for chave in ("palette", "cmap"):
            if chave in kws:
                valor = kws[chave]
                if (t := _texto(valor)) is not None:
                    uso["paleta"] = t
                elif isinstance(valor, (ast.Dict, ast.List)):
                    uso["paleta_lista"] = True       #cores escolhidas à mão
                elif isinstance(valor, ast.Call) and valor.args and _texto(valor.args[0]):
                    uso["paleta"] = _texto(valor.args[0])   

        uso["centrada"] = "center" in kws or "norm" in kws
        usos.append(uso)
    return usos


#Regras
def auditar_cor(codigo: str, perfil: dict,
                classificacao_agente: dict[str, str] | None = None) -> list[str]:
    """
    Aplica as regras R1–R5. Devolve a lista de problemas encontrados

    classificacao_agente: {coluna: tipo_paleta} vindo do agente de cor,
    usado só quando a paleta não é reconhecida pelo nome
    """
    classificacao_agente = classificacao_agente or {}
    try:
        usos = extrair_usos_de_cor(codigo)
    except SyntaxError as e:
        return [f"O código tem um erro de sintaxe (linha {e.lineno}): {e.msg}"]

    problemas = []
    for u in usos:
        onde = f"linha {u['linha']} ({u['funcao']})"
        col = u["coluna_cor"]
        info = perfil.get(col) if col else None
        tipo_dados = info["tipo"] if info else None
        tipo_paleta = classificar_paleta(u["paleta"]) if u["paleta"] else (
            "qualitativa" if u["paleta_lista"] else None)
        if tipo_paleta in (None, "desconhecida") and col in classificacao_agente:
            tipo_paleta = classificacao_agente[col]        # o agente classificou-a
            if not u["paleta"]:
                u["paleta"] = "(definida no código)"

        #R1 — arco-íris
        if tipo_paleta == "arco-íris":
            problemas.append(
                f"[R1] {onde}: a paleta '{u['paleta']}' é arco-íris. Não é "
                "percetualmente uniforme e cria fronteiras falsas. Usa uma "
                "paleta sequencial (ex.: 'viridis', 'Blues') ou divergente ('RdBu').")
            continue

        if tipo_dados is None or tipo_paleta in (None, "desconhecida"):
            continue   # não há informação suficiente para avaliar

        #R2 — categórica com paleta não qualitativa
        if tipo_dados == "categórica" and tipo_paleta != "qualitativa":
            problemas.append(
                f"[R2] {onde}: '{col}' é categórica mas usa a paleta "
                f"{tipo_paleta} '{u['paleta']}'. Uma paleta {tipo_paleta} sugere "
                "uma ordem que não existe. Usa uma paleta qualitativa "
                "(ex.: 'colorblind', 'Set2').")

        #R3 — contínua com paleta qualitativa
        if tipo_dados == "quantitativa" and tipo_paleta == "qualitativa":
            problemas.append(
                f"[R3] {onde}: '{col}' é quantitativa mas usa uma paleta "
                "qualitativa. Cores sem ordem não mostram magnitude. Usa uma "
                "paleta sequencial (ex.: 'viridis', 'Blues').")

        #R4 — divergente sem ponto neutro ou não centrada
        if tipo_paleta == "divergente" and tipo_dados == "quantitativa":
            if info["min"] >= 0 or info["max"] <= 0:
                problemas.append(
                    f"[R4] {onde}: paleta divergente em '{col}', mas os dados "
                    f"vão de {info['min']:g} a {info['max']:g} e não têm um ponto "
                    "neutro. Usa uma paleta sequencial.")
            elif not u["centrada"]:
                problemas.append(
                    f"[R4] {onde}: paleta divergente em '{col}' sem estar "
                    "centrada em 0. Acrescenta center=0 (heatmap) ou "
                    "norm=TwoSlopeNorm(0) para a cor neutra corresponder a 0.")

        #R5 — demasiadas categorias
        if tipo_paleta == "qualitativa" and tipo_dados == "categórica" \
                and info["n_unicos"] > MAX_CATEGORIAS:
            problemas.append(
                f"[R5] {onde}: '{col}' tem {info['n_unicos']} categorias, mais "
                f"do que as {MAX_CATEGORIAS} cores que se distinguem com "
                "segurança. Agrupa categorias, usa facetas ou não uses cor.")

    return problemas
