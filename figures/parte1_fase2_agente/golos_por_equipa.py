import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Calcular o total de golos marcados em casa por cada equipa
golos_casa = (
    df.groupby("HomeTeam")["FTHG"].sum().reset_index(name="TotalGolosCasa")
)

# Ordenar as equipas pelo total de golos (crescente para o dot plot ficar de baixo para cima ou descendente)
golos_casa = golos_casa.sort_values(by="TotalGolosCasa", ascending=True)

# Configurar o estilo visual inspirado em Claus O. Wilke
sns.set_theme(style="whitegrid", font="sans-serif")
fig, ax = plt.subplots(figsize=(8, 6))

# Paleta sequencial (uma cor única com tom forte para destacar os pontos)
cor_principal = "#2b5c8f"

# Dot plot ordenado usando plt.scatter ou sns.stripplot
ax.hlines(
    y=golos_casa["HomeTeam"],
    xmin=0,
    xmax=golos_casa["TotalGolosCasa"],
    color="#cccccc",
    linestyle="solid",
    linewidth=1.5,
    zorder=1,
)

ax.scatter(
    golos_casa["TotalGolosCasa"],
    golos_casa["HomeTeam"],
    color=cor_principal,
    s=70,
    zorder=2,
    edgecolor="black",
    linewidth=0.5,
)

# Rótulos e título em português
ax.set_title(
    "Total de Golos Marcados em Casa por Equipas (I Liga)",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Total de Golos Marcados em Casa (FTHG)", fontsize=11, labelpad=10)
ax.set_ylabel("Equipa da Casa (HomeTeam)", fontsize=11, labelpad=10)

# Remover margens excessivas e ajustar eixos
ax.set_xlim(left=0)
ax.xaxis.grid(True, linestyle="--", alpha=0.7)
ax.yaxis.grid(False)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")