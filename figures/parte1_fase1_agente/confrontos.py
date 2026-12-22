import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração estética seguindo os princípios de Claus O. Wilke
plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["figure.figsize"] = (12, 10)

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a matriz de pivô para o mapa de calor (Heatmap)
# Linhas: HomeTeam, Colunas: AwayTeam, Valores: FTHG
pivot_df = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="FTHG", aggfunc="sum"
)

# Criar a figura
fig, ax = plt.subplots()

# Como se trata de quantidades de golos, usamos uma paleta sequencial (ex: 'Blues')
# Removido o argumento 'na_val' que causava o erro no seaborn/matplotlib
sns.heatmap(
    pivot_df,
    cmap="Blues",
    annot=True,
    fmt="g",
    cbar_kws={"label": "Golos Marcados pela Equipa da Casa (FTHG)"},
    linewidths=0.5,
    ax=ax,
)

# Títulos e rótulos em português
ax.set_title(
    "Golos Marcados pela Equipa da Casa por Confronto (I Liga)",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Equipa Visitante", fontsize=12, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=12, labelpad=10)

# Ajustar rotação dos rótulos para melhor legibilidade
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")