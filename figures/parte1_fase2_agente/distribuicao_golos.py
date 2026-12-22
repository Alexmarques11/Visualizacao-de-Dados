import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# Configuração de estilo inspirada em Claus O. Wilke (limpa, minimalista)
sns.set_theme(style="white", font="sans-serif")
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

# Leitura dos dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Criação da figura
fig, ax = plt.subplots(figsize=(8, 5))

# Histograma com curva de densidade (KDE) para TotalGoals
# Como TotalGoals é quantitativa discreta, usamos paleta sequencial (azul neutro/clássico)
sns.histplot(
    data=df,
    x="TotalGoals",
    binwidth=1,
    discrete=True,
    kde=True,
    color="#2b5c8f",
    alpha=0.6,
    ax=ax
)

# Títulos e rótulos em português
ax.set_title("Distribuição do Total de Golos por Jogo (I Liga)", fontsize=14, fontweight="bold", pad=15)
ax.set_xlabel("Total de Golos", fontsize=11, labelpad=10)
ax.set_ylabel("Número de Jogos", fontsize=11, labelpad=10)

# Remover spines desnecessários (princípio de Wilke para reduzir "chart junk")
sns.despine(top=True, right=True)

# Ajustar limites e grelha subtil no eixo y
ax.set_axisbelow(True)
ax.grid(axis='y', linestyle='--', alpha=0.5, color='#e0e0e0')

# Guardar figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")