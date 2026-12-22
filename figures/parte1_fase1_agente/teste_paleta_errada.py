import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração de estilo inspirada em Claus O. Wilke
sns.set_theme(style="whitegrid", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Mapear o resultado para uma legenda mais intuitiva em português
mapping_ftr = {"H": "Vitória Casa", "A": "Vitória Fora", "D": "Empate"}
df["Resultado"] = df["FTR"].map(mapping_ftr)

# Criar a figura
fig, ax = plt.subplots(figsize=(8, 6))

# Gráfico de dispersão
# Correção: Uso de paleta qualitativa ("Set2" ou "tab10") em vez de sequencial para dados categóricos nominais
sns.scatterplot(
    data=df,
    x="HS",
    y="HST",
    hue="Resultado",
    palette="Set2",
    alpha=0.85,
    s=70,
    edgecolor="w",
    linewidth=0.5,
    ax=ax,
)

# Títulos e rótulos em português (Claus O. Wilke: títulos claros e informativos)
ax.set_title(
    "Relação entre Remates e Remates à Baliza da Equipa da Casa",
    fontsize=14,
    pad=15,
    weight="bold",
    loc="left",
)
ax.set_xlabel("Remates Totais da Casa (HS)", fontsize=11, labelpad=10)
ax.set_ylabel("Remates à Baliza da Casa (HST)", fontsize=11, labelpad=10)

# Ajustar legenda
plt.legend(
    title="Resultado do Jogo",
    frameon=True,
    facecolor="white",
    edgecolor="none",
    bbox_to_anchor=(1.02, 1),
    loc="upper left",
)

# Limpar spines desnecessárias
sns.despine(top=True, right=True)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")