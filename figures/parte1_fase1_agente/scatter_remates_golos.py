import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração do estilo inspirada em Claus O. Wilke
sns.set_theme(style="white", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Carregar os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a figura
fig, ax = plt.subplots(figsize=(8, 6))

# Mapear as legendas do resultado final para português e definir uma paleta qualitativa
tradução_ftr = {"H": "Vitória Casa", "D": "Empate", "A": "Vitória Fora"}
df["FTR_Label"] = df["FTR"].map(tradução_ftr)

# Paleta qualitativa adequada para categorias discretas (Wilke, cap. 4)
palete_cores = {
    "Vitória Casa": "#0072B2",  # Azul
    "Empate": "#E69F00",  # Laranja
    "Vitória Fora": "#CC79A7",  # Rosa/Roxo
}

# Como HS e FTHG são discretos, adicionamos um leve 'jitter' para evitar sobreposição excessiva de pontos
sns.stripplot(
    data=df,
    x="FTHG",
    y="HS",
    hue="FTR_Label",
    palette=palete_cores,
    dodge=True,
    jitter=0.25,
    alpha=0.8,
    size=7,
    ax=ax,
)

# Personalização dos eixos e títulos
ax.set_title(
    "Remates vs. Golos da Equipa da Casa por Resultado Final",
    fontsize=14,
    pad=15,
    loc="left",
    fontweight="bold",
)
ax.set_xlabel("Golos da Equipa da Casa (FTHG)", fontsize=11, labelpad=10)
ax.set_ylabel("Remates da Equipa da Casa (HS)", fontsize=11, labelpad=10)

# Ajustar legenda
handles, labels = ax.get_legend_handles_labels()
ax.legend(
    handles=handles,
    labels=labels,
    title="Resultado Final",
    frameon=False,
    loc="upper left",
)

# Remover moldura superior e direita (clean look)
sns.despine(top=True, right=True)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")