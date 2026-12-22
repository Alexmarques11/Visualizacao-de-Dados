import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração do estilo inspirada em Claus O. Wilke (limpo, sem chartjunk)
sns.set_theme(style="white", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Calcular a mediana dos remates em casa por equipa para ordenar o gráfico de forma informativa
order = (
    df.groupby("HomeTeam")["HS"]
    .median()
    .sort_values(ascending=False)
    .index
)

# Criar a figura
fig, ax = plt.subplots(figsize=(10, 8))

# Paleta sequencial única (cor base consistente com variação de tom/intensidade, ou cor neutra única)
base_color = "#1f77b4"

# Usar boxplot combinado com stripplot (jitter) para mostrar a distribuição completa e os pontos individuais
sns.boxplot(
    data=df,
    x="HS",
    y="HomeTeam",
    order=order,
    color=base_color,
    boxprops=dict(alpha=0.6),
    fliersize=0,
    ax=ax,
)

sns.stripplot(
    data=df,
    x="HS",
    y="HomeTeam",
    order=order,
    color=base_color,
    size=5,
    jitter=0.2,
    alpha=0.8,
    ax=ax,
)

# Rótulos e título em português, seguindo as boas práticas de visualização
ax.set_title(
    "Distribuição dos Remates em Casa por Equipa (I Liga 2025/26)",
    fontsize=14,
    pad=15,
    weight="bold",
    loc="left",
)
ax.set_xlabel("Número de Remates em Casa (HS)", fontsize=11, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=11, labelpad=10)

# Remover espinhas desnecessárias (top e right)
sns.despine(left=True, bottom=False)

# Ajustar grelha no eixo X para facilitar a leitura dos valores
ax.xaxis.grid(True, linestyle="--", alpha=0.5, color="#cccccc")
ax.yaxis.grid(False)

plt.tight_layout()
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")