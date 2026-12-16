import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a tabela pivô para o heatmap
# Linhas: equipa da casa, Colunas: equipa visitante, Valores: diferença de golos (GoalDiff)
# Como pode haver múltiplos jogos entre as mesmas equipas, tiramos a média (ou soma)
pivot_df = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="GoalDiff", aggfunc="mean"
)

# Configurar o estilo de acordo com os princípios de Claus O. Wilke
sns.set_theme(style="white", font="sans-serif")
fig, ax = plt.subplots(figsize=(10, 8))

# Como a diferença de golos tem um ponto neutro lógico (zero), usamos uma paleta divergente
# Valores positivos (vitória da casa) vs negativos (vitória fora)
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
    weight="bold",
)
ax.set_xlabel("Equipa Visitante", fontsize=12, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=12, labelpad=10)

# Ajustar rotação dos rótulos para melhor legibilidade
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")