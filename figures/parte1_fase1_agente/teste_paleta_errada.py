import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração do estilo inspirada em Claus O. Wilke (limpo, sem chartjunk)
sns.set_theme(style="whitegrid", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a figura
fig, ax = plt.subplots(figsize=(8, 6))

# Mapear os resultados para labels mais compreensíveis em português
mapping_ftr = {"H": "Vitória Casa", "D": "Empate", "A": "Vitória Fora"}
df["Resultado"] = df["FTR"].map(mapping_ftr)

# Gráfico de dispersão
sns.scatterplot(
    data=df,
    x="HS",
    y="HST",
    hue="Resultado",
    palette="viridis",
    alpha=0.8,
    s=70,
    ax=ax,
)

# Títulos e rótulos em português
ax.set_title(
    "Remates vs. Remates à Baliza da Equipa da Casa (I Liga 2025/26)",
    fontsize=14,
    pad=15,
    fontweight="bold",
)
ax.set_xlabel("Remates Totais (HS)", fontsize=11, labelpad=10)
ax.set_ylabel("Remates à Baliza (HST)", fontsize=11, labelpad=10)

# Legenda limpa
handles, labels = ax.get_legend_handles_labels()
ax.legend(
    handles=handles,
    labels=labels,
    title="Resultado do Jogo",
    frameon=True,
    facecolor="white",
    edgecolor="none",
)

# Ajustar limites para evitar cortes
ax.set_xlim(left=0)
ax.set_ylim(bottom=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")