import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Configuração do estilo estilo Wilke (limpo, sem chartjunk)
plt.style.use("seaborn-v0_8-white")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

fig, ax = plt.subplots(figsize=(8, 5))

# Mapear os resultados para português conforme as boas práticas
traducao_ftr = {"H": "Vitória da Casa", "D": "Empate", "A": "Vitória de Fora"}
df["FTR_pt"] = df["FTR"].map(traducao_ftr)

# Paleta qualitativa adequada para categorias sem ordem inerente (Canto/Wilke)
paleta = {"Vitória da Casa": "#2b5c8f", "Empate": "#7f7f7f", "Vitória de Fora": "#d95f02"}

# Curvas de densidade sobrepostas (KDE plot)
sns.kdeplot(
    data=df,
    x="TotalGoals",
    hue="FTR_pt",
    palette=paleta,
    fill=True,
    common_norm=False,
    alpha=0.4,
    linewidth=1.5,
    ax=ax,
)

# Títulos e rótulos em português
ax.set_title(
    "Distribuição do Total de Golos por Jogo segundo o Resultado Final",
    fontsize=14,
    pad=15,
    loc="left",
    fontweight="bold",
)
ax.set_xlabel("Total de Golos", fontsize=11, labelpad=10)
ax.set_ylabel("Densidade de probabilidade", fontsize=11, labelpad=10)

# Remover moldura superior e direita (Clean look)
sns.despine(top=True, right=True)

# Legenda limpa
sns.move_legend(
    ax,
    "upper right",
    title="Resultado Final",
    frameon=False,
    labels=["Vitória da Casa", "Empate", "Vitória de Fora"],
)

plt.tight_layout()
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")