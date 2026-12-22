import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Configuração de estilo inspirada em Claus O. Wilke
plt.style.use("seaborn-v0_8-whitegrid")
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a tabela pivô com as equipas da casa, equipas visitantes e a média de FTHG
pivot_df = df.pivot_table(
    index="HomeTeam", columns="AwayTeam", values="FTHG", aggfunc="mean"
)

# Criar a figura
fig, ax = plt.subplots(figsize=(10, 8))

# Como FTHG representa quantidades (golos), usamos uma paleta sequencial ('Blues')
# O argumento na_val_color foi removido por incompatibilidade com a versão atual do matplotlib
sns.heatmap(
    pivot_df,
    ax=ax,
    cmap="Blues",
    annot=True,
    fmt=".0f",
    cbar_kws={"label": "Golos Marcados pela Equipa da Casa (FTHG)"},
    linewidths=0.5,
    linecolor="white",
)

# Títulos e rótulos em português, seguindo as boas práticas de legibilidade
ax.set_title(
    "Golos Marcados pelas Equipas da Casa contra Equipas Visitantes",
    fontsize=14,
    pad=15,
    weight="bold",
)
ax.set_xlabel("Equipa Visitante", fontsize=12, labelpad=10)
ax.set_ylabel("Equipa da Casa", fontsize=12, labelpad=10)

# Ajustar rotação dos rótulos para melhor leitura
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")