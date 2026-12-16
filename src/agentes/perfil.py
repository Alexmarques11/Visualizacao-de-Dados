"""
perfil.py — Perfil do dataset

Descreve cada coluna (tipo, cardinalidade, intervalo) para:
  1. o LLM saber que dados tem disponíveis;
  2. o nó de auditoria saber se uma variável é categórica ou contínua.
"""

import pandas as pd


def tipo_variavel(serie: pd.Series) -> str:
    """Classifica uma coluna como 'temporal', 'categórica' ou 'quantitativa'."""
    if pd.api.types.is_datetime64_any_dtype(serie):
        return "temporal"
    if pd.api.types.is_numeric_dtype(serie) and not pd.api.types.is_bool_dtype(serie):
        return "quantitativa"
    return "categórica"


def perfilar(df: pd.DataFrame) -> dict:
    """Devolve um dicionário {coluna: {tipo, n_unicos, min, max, exemplos}}."""
    perfil = {}
    for col in df.columns:
        s = df[col]
        info = {"tipo": tipo_variavel(s), "n_unicos": int(s.nunique())}
        if info["tipo"] == "quantitativa":
            info["min"] = float(s.min())
            info["max"] = float(s.max())
        elif info["tipo"] == "categórica":
            info["exemplos"] = [str(v) for v in s.dropna().unique()[:5]]
        perfil[col] = info
    return perfil


def perfil_texto(perfil: dict) -> str:
    """Versão em texto do perfil, para incluir no prompt do LLM."""
    linhas = []
    for col, info in perfil.items():
        txt = f"- {col}: {info['tipo']}, {info['n_unicos']} valores distintos"
        if "min" in info:
            txt += f", de {info['min']:g} a {info['max']:g}"
        if "exemplos" in info:
            txt += f", ex.: {', '.join(info['exemplos'])}"
        linhas.append(txt)
    return "\n".join(linhas)
