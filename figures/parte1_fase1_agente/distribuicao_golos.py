import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Configuração do estilo inspirada em Claus O. Wilke (Clean, Minimalist)
plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(8, 5))

# Como 'TotalGoals' é uma quantidade discreta, usamos um gráfico de barras (histograma discreto)
# Paleta sequencial, pois trata-se de quantidades
color = "#2b5c8f"

sns.countplot(data=df, x="TotalGoals", color=color, ax=ax)

# Remover molduras desnecessárias (despine)
sns.despine(top=True, right=True)

# Títulos e rótulos em português, claros e informativos
ax.set_title(
    "Distribuição do Total de Golos por Jogo (I Liga 2025/26)",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Total de Golos no Jogo", fontsize=11, labelpad=10)
ax.set_ylabel("Número de Jogos", fontsize=11, labelpad=10)

# Ajustar ticks e grelha
ax.grid(axis="x")
ax.set_axisbelow(True)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")