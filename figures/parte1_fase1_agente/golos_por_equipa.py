import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração de estilo inspirada em Claus O. Wilke (Clean, minimalista)
sns.set_theme(style="white", font="sans-serif")
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8

# Leitura dos dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Agrupar e somar os golos marcados em casa por equipa
home_goals = (
    df.groupby("HomeTeam")["FTHG"].sum().reset_index(name="TotalFTHG")
)

# Ordenar as equipas por ordem decrescente de golos
home_goals = home_goals.sort_values(by="TotalFTHG", ascending=True)

# Criar a figura
fig, ax = plt.subplots(figsize=(10, 8))

# Como é uma quantidade por categoria (sequencial), usamos uma cor única consistente (azul primário)
# em vez de uma paleta arco-íris, garantindo clareza e legibilidade.
primary_color = "#2b5c8f"

ax.barh(
    home_goals["HomeTeam"],
    home_goals["TotalFTHG"],
    color=primary_color,
    height=0.7,
)

# Remover espinhas desnecessárias (top e right)
sns.despine(left=True, bottom=False)

# Rótulos e título em português
ax.set_xlabel("Total de Golos Marcados em Casa", fontsize=11, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=11, labelpad=10)
ax.set_title(
    "Total de Golos Marcados em Casa por Equipa (I Liga)",
    fontsize=14,
    pad=15,
    weight="bold",
)

# Ajustes finais no eixo x para legibilidade
ax.xaxis.grid(True, linestyle="--", alpha=0.5, color="#cccccc")
ax.set_axisbelow(True)

plt.tight_layout()

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")