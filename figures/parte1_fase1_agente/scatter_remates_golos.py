import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Configuração do estilo inspirada em Claus O. Wilke
sns.set_theme(style="whitegrid", font="sans-serif")
plt.figure(figsize=(8, 6))

# Mapeamento e paleta de cores para a variável qualitativa FTR (Resultado Final)
# H: Vitória da casa, D: Empate, A: Vitória fora
palette = {"H": "#0072B2", "D": "#E69F00", "A": "#CC79A7"}

# Como HS e FTHG são discretos, usamos jitter ligeiro para evitar sobreposição excessiva (overplotting)
ax = sns.stripplot(
    data=df,
    x="HS",
    y="FTHG",
    hue="FTR",
    palette=palette,
    jitter=0.2,
    size=7,
    alpha=0.8,
    linewidth=0.5,
    edgecolor="white",
)

# Títulos e rótulos em português
plt.title(
    "Relação entre Remates da Equipa da Casa e Golos Marcados",
    fontsize=14,
    pad=15,
    fontweight="bold",
)
plt.xlabel("Remates da Equipa da Casa (HS)", fontsize=12)
plt.ylabel("Golos da Equipa da Casa (FTHG)", fontsize=12)

# Ajustar a legenda de forma explícita e consistente com a paleta
labels_map = {"H": "Vitória da Casa", "D": "Empate", "A": "Vitória Fora"}
handles, _ = ax.get_legend_handles_labels()
# Garantir que legend handles correspondem estritamente à ordem da paleta/chaves
new_handles = [plt.Line2D([0], [0], marker='o', color='w', markerfacecolor=palette[key], markersize=8) for key in palette.keys()]
plt.legend(
    handles=new_handles,
    labels=[labels_map[key] for key in palette.keys()],
    title="Resultado Final",
    frameon=True,
    facecolor="white",
    edgecolor="none",
)

# Ajustar limites e formatação geral
plt.tight_layout()

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")