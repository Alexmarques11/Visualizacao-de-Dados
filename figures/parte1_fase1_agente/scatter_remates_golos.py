import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração do estilo seguindo os princípios de Claus O. Wilke
sns.set_theme(style="whitegrid", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a figura
fig, ax = plt.subplots(figsize=(8, 6))

# Paleta qualitativa para o resultado final (FTR)
# H: Home Win, D: Draw, A: Away Win
palette = {"H": "#2ca02c", "D": "#7f7f7f", "A": "#d62728"}
labels = {"H": "Vitória Casa", "D": "Empate", "A": "Vitória Fora"}

# Como HS e FTHG podem ter pontos sobrepostos (valores discretos),
# usamos 'jitter' implícito ou transparência (alpha) para revelar densidade.
# O seaborn desvia ligeiramente os pontos categóricos, mas aqui FTHG é quantitativo discreto.
# Usamos um strip plot ou scatter com jitter para evitar sobreposição excessiva.
sns.stripplot(
    data=df,
    x="FTHG",
    y="HS",
    hue="FTR",
    palette=palette,
    dodge=True,
    jitter=0.25,
    alpha=0.7,
    size=7,
    ax=ax,
)

# Ajustes de títulos e eixos
ax.set_title(
    "Remates vs. Golos da Equipa da Casa por Resultado Final",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Golos da Equipa da Casa (FTHG)", fontsize=11, labelpad=10)
ax.set_ylabel("Remates da Equipa da Casa (HS)", fontsize=11, labelpad=10)

# Personalizar a legenda
handles, current_labels = ax.get_legend_handles_labels()
# Mapear as legendas para português
new_labels = [labels.get(l, l) for l in current_labels]
ax.legend(
    handles=handles,
    labels=new_labels,
    title="Resultado Final",
    frameon=True,
    facecolor="white",
    edgecolor="none",
)

# Remover moldura desnecessária (despine)
sns.despine(ax=ax, top=True, right=True)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")