import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Configuração do estilo de acordo com Claus O. Wilke (fundo limpo, sem elementos supérfluos)
sns.set_theme(style="white", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Criar a figura
fig, ax = plt.subplots(figsize=(8, 6))

# Mapear os resultados para português para a legenda
resultado_map = {"H": "Vitória Casa", "D": "Empate", "A": "Vitória Fora"}
df["FTR_pt"] = df["FTR"].map(resultado_map)

# Gráfico de dispersão (HS vs HST) colorido pelo resultado (FTR) com paleta qualitativa
sns.scatterplot(
    data=df,
    x="HS",
    y="HST",
    hue="FTR_pt",
    palette="Set2",
    alpha=0.8,
    s=70,
    edgecolor="w",
    linewidth=0.5,
    ax=ax,
)

# Rótulos e título em português
ax.set_title(
    "Relação entre Remates e Remates à Baliza da Equipa da Casa",
    fontsize=14,
    pad=15,
    weight="bold",
    loc="left",
)
ax.set_xlabel("Remates Totais (HS)", fontsize=11, labelpad=10)
ax.set_ylabel("Remates à Baliza (HST)", fontsize=11, labelpad=10)

# Ajustar legenda
sns.move_legend(
    ax,
    "upper left",
    bbox_to_anchor=(1, 1),
    frameon=False,
    title="Resultado Final",
)

# Remover molduras desnecessárias (top e right)
sns.despine(top=True, right=True)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")