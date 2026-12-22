from pathlib import Path

import pandas as pd

# Configuração
ROOT = Path(__file__).resolve().parent.parent      # pasta do projeto
ENTRADA = ROOT / "data" / "raw" / "P1_2526.csv"
SAIDA = ROOT / "data" / "processed" / "liga.csv"

COLUNAS = [
    "Date", "Time", "HomeTeam", "AwayTeam",
    "FTHG", "FTAG", "FTR", "HTHG", "HTAG", "HTR",
    "HS", "AS", "HST", "AST", "HF", "AF", "HC", "AC",
    "HY", "AY", "HR", "AR",
    "AvgH", "AvgD", "AvgA",
]

# Nomes das equipas em português (o CSV original usa nomes em inglês)
NOMES = {
    "Sp Lisbon": "Sporting", "Porto": "FC Porto", "Benfica": "Benfica",
    "Sp Braga": "SC Braga", "Guimaraes": "Vitória SC", "Famalicao": "Famalicão",
    "Gil Vicente": "Gil Vicente", "Moreirense": "Moreirense",
    "Santa Clara": "Santa Clara", "Arouca": "Arouca", "Estoril": "Estoril",
    "Casa Pia": "Casa Pia", "Rio Ave": "Rio Ave", "Nacional": "Nacional",
    "Estrela": "Estrela Amadora", "Alverca": "Alverca", "Tondela": "Tondela",
    "AVS": "AVS",
}



# Funções
def ler(caminho: Path) -> pd.DataFrame:
    "Lê o CSV original e fica só com as colunas necessárias."
    return pd.read_csv(caminho, usecols=COLUNAS, encoding="utf-8-sig")


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    """Converte tipos e acrescenta variáveis derivadas úteis."""
    df["Date"] = pd.to_datetime(df["Date"], dayfirst=True)

    # Nomes das equipas em português
    df["HomeTeam"] = df["HomeTeam"].replace(NOMES)
    df["AwayTeam"] = df["AwayTeam"].replace(NOMES)

    # Variáveis derivadas
    df["TotalGoals"] = df["FTHG"] + df["FTAG"]     
    df["GoalDiff"] = df["FTHG"] - df["FTAG"]       

    df = df.sort_values(["Date", "Time", "HomeTeam"])
    return df.reset_index(drop=True)


def resumo(df: pd.DataFrame) -> None:
    """Mostra um pequeno resumo para confirmar que correu bem."""
    print("Resumo")
    print(f"  Jogos            : {len(df)}")
    print(f"  Equipas          : {df['HomeTeam'].nunique()}")
    print(f"  Período          : {df['Date'].min():%d/%m/%Y} a "
          f"{df['Date'].max():%d/%m/%Y}")
    print(f"  Valores em falta : {df.isna().sum().sum()}")


# Programa principal
def main() -> None:
    if not ENTRADA.exists():
        raise SystemExit(f"Ficheiro não encontrado: {ENTRADA.relative_to(ROOT)}")

    liga = limpar(ler(ENTRADA))

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    liga.to_csv(SAIDA, index=False)
    print(f"Guardado em {SAIDA.relative_to(ROOT)}\n")

    resumo(liga)


if __name__ == "__main__":
    main()