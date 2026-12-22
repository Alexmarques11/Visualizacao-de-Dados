import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar uma tabela dinâmica com a média da diferença de golos (GoalDiff)
# Linhas: equipa da casa (HomeTeam), Colunas: equipa visitante (AwayTeam)
pivot_df = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="GoalDiff", aggfunc="mean"
)

# Configurar a figura de acordo com as diretrizes do Wilke (limpa, focada nos dados)
fig, ax = plt.subplots(figsize=(10, 8))

# Como a diferença de golos (GoalDiff) tem um ponto neutro (0) e vai de negativo a positivo,
# utilizamos uma paleta divergente centrada em zero (ex: 'vlag' ou 'coolwarm').
sns.heatmap(
    pivot_df,
    ax=ax,
    cmap="vlag",
    center=0,
    cbar_kws={"label": "Diferença Média de Golos (Casa - Fora)"},
    linewidths=0.5,
    linecolor="white",
    square=True,
)

# Títulos e rótulos em português
ax.set_title(
    "Diferença Média de Golos por Confronto (I Liga 2025/26)",
    fontsize=14,
    pad=15,
    fontweight="bold",
)
ax.set_xlabel("Equipa Visitante", fontsize=11, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=11, labelpad=10)

# Ajustar rotação dos rótulos para melhor legibilidade
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura sem cortes
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")