import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a tabela pivô com a média da diferença de golos (GoalDiff)
# Linhas: equipa da casa (HomeTeam), Colunas: equipa visitante (AwayTeam)
pivot_df = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="GoalDiff", aggfunc="mean"
)

# Configurar a figura
fig, ax = plt.subplots(figsize=(10, 8))

# Como a diferença de golos tem um ponto neutro (zero) onde a equipa da casa empata,
# utilizamos uma paleta divergente centrada em zero (ex: "vlag" ou "coolwarm").
sns.heatmap(
    pivot_df,
    cmap="vlag",
    center=0,
    annot=True,
    fmt=".1f",
    linewidths=0.5,
    cbar_kws={"label": "Média da Diferença de Golos (Casa - Fora)"},
    ax=ax,
)

# Títulos e rótulos em português, seguindo os princípios de Claus O. Wilke
ax.set_title(
    "Diferença Média de Golos por Confronto (I Liga 2025/26)",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Equipa Visitante", fontsize=11, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=11, labelpad=10)

# Ajustar rotação dos rótulos para melhor legibilidade
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")