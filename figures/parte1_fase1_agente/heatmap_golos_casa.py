import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criar a tabela pivô com a média ou soma de golos marcados pela equipa da casa (FTHG)
# Como tipicamente há 1 ou 2 jogos entre as mesmas equipas, usamos a média ou soma.
# Se houver apenas um jogo por par, o sum/mean dá o valor exato.
pivot_df = df.pivot_table(
    index="HomeTeam", 
    columns="AwayTeam", 
    values="FTHG", 
    aggfunc="sum"
)

# Configurar o estilo de acordo com Claus O. Wilke (limpo, sem elementos supérfluos)
plt.figure(figsize=(12, 10))
sns.set_theme(style="white", font="sans-serif")

# Como estamos a mostrar quantidades de golos (contínua/sequencial), 
# usamos uma paleta sequencial (ex: "YlGnBu" ou "Blues")
ax = sns.heatmap(
    pivot_df, 
    cmap="Blues", 
    annot=True, 
    fmt="g", 
    cbar_kws={"label": "Golos Marcados (Equipa da Casa)"},
    linewidths=0.5,
    linecolor="white",
    square=True
)

# Títulos e rótulos em português
plt.title("Golos Marcados pela Equipas da Casa contra Equipas Visitantes", fontsize=14, pad=15, weight="bold")
plt.xlabel("Equipa Visitante", fontsize=12, labelpad=10)
plt.ylabel("Equipa da Casa", fontsize=12, labelpad=10)

# Ajustar rotação dos rótulos para melhor leitura
plt.xticks(rotation=45, ha="right")
plt.yticks(rotation=0)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")