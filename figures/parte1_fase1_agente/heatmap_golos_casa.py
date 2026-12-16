import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração de estilo inspirada em Claus O. Wilke (limpo, legível, sem adornos excessivos)
plt.style.use("seaborn-v0_8-white")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["font.family"] = "sans-serif"

# Leitura dos dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a tabela pivô com as equipas da casa nas linhas, equipas visitantes nas colunas
# e a média (ou soma/último valor) dos golos marcados pela equipa da casa (FTHG).
# Como tipicamente há um jogo por cruzamento (ou poucos), usamos 'mean' ou 'sum'.
pivot_goals = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="FTHG", aggfunc="mean"
)

# Criar a figura
fig, ax = plt.subplots(figsize=(10, 8))

# Como FTHG representa quantidades (golos marcados), usamos uma paleta sequencial.
# "YlGnBu" (Yellow-Green-Blue) funciona muito bem para matrizes e quantidades.
sns.heatmap(
    pivot_goals,
    cmap="YlGnBu",
    annot=True,
    fmt=".0f",
    linewidths=0.5,
    cbar_kws={"label": "Média de Golos da Equipas da Casa (FTHG)"},
    ax=ax,
    square=True,
)

# Títulos e rótulos em português
ax.set_title(
    "Golos Marcados pela Equipas da Casa por Confronto",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Equipa Visitante", fontsize=12, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=12, labelpad=10)

# Ajustar rotação dos rótulos para melhor legibilidade
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura sem cortes
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")