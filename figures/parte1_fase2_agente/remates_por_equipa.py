import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Configuração do estilo de acordo com Claus O. Wilke (fundo limpo, sem chartjunk)
sns.set_theme(style="whitegrid", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Calcular a mediana dos remates em casa (HS) por equipa para ordenação
order_teams = (
    df.groupby("HomeTeam")["HS"]
    .median()
    .sort_values(ascending=False)
    .index
)

# Criar a figura
fig, ax = plt.subplots(figsize=(10, 6))

# Paleta de cor: cor única (quantitativa/categórica simples) para evitar poluição visual excessiva em 18 grupos
base_color = "#2b5c8f"

sns.boxplot(
    data=df,
    x="HomeTeam",
    y="HS",
    order=order_teams,
    color=base_color,
    fliersize=3,
    ax=ax,
)

# Rótulos e título em português
ax.set_title(
    "Distribuição dos Remates em Casa (HS) por Equipa (I Liga)",
    fontsize=14,
    pad=15,
    fontweight="bold",
)
ax.set_xlabel("Equipa da Casa", fontsize=11, labelpad=10)
ax.set_ylabel("Remates (HS)", fontsize=11, labelpad=10)

# Rotação dos rótulos do eixo X para legibilidade (18 equipas)
plt.xticks(rotation=45, ha="right")

# Remover molduras desnecessárias
sns.despine(top=True, right=True)

# Ajustar layout
plt.tight_layout()

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")