import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a tabela pivô para o heatmap
# Linhas: HomeTeam, Colunas: AwayTeam, Valores: FTHG (média ou soma)
# Como um jogo por linha, a soma ou média representa os golos. Vamos usar a soma.
pivot_df = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="FTHG", aggfunc="sum"
)

# Configuração da figura seguindo os princípios de Claus Wilke
fig, ax = plt.subplots(figsize=(10, 8))

# Paleta sequencial apropriada para quantidades (golos)
sns.heatmap(
    pivot_df,
    cmap="Blues",
    annot=True,
    fmt="g",
    cbar_kws={"label": "Golos Marcados (Equipa da Casa)"},
    linewidths=0.5,
    ax=ax,
)

# Títulos e rótulos em português
ax.set_title(
    "Golos Marcados pela Equipa da Casa por Confronto (I Liga)",
    fontsize=14,
    pad=15,
)
ax.set_xlabel("Equipa Visitante (AwayTeam)", fontsize=11, labelpad=10)
ax.set_ylabel("Equipa da Casa (HomeTeam)", fontsize=11, labelpad=10)

# Ajustar rotação dos rótulos para melhor legibilidade
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")