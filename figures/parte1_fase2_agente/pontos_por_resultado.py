import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_data(DADOS, parse_dates=["Date"]) if 'pd.read_data' in globals() else pd.read_csv(DADOS, parse_dates=["Date"])

# Configuração do estilo de acordo com os princípios de Claus O. Wilke
plt.style.use("seaborn-v0_8-whitegrid")
fig, ax = plt.subplots(figsize=(6, 4.5))

# Mapeamento das categorias de FTR para termos mais legíveis em português
traducoes_ftr = {"H": "Vitória Casa", "D": "Empate", "A": "Vitória Fora"}
df["FTR_Label"] = df["FTR"].map(traducoes_ftr)

# Ordem lógica para as categorias
ordem = ["Vitória Casa", "Empate", "Vitória Fora"]

# Paleta qualitativa minimalista (Wilke: cores consistentes para categorias)
paleta = ["#2b5c8f", "#7f7f7f", "#d95f02"]

# Gráfico de barras (countplot)
sns.countplot(
    data=df,
    x="FTR_Label",
    order=ordem,
    palette=paleta,
    ax=ax,
    edgecolor="none"
)

# Garantir que o eixo Y começa em zero (regra obrigatória)
ax.set_ylim(bottom=0)

# Rótulos e títulos claros em português
ax.set(
    xlabel="Resultado Final do Jogo",
    ylabel="Número de Jogos",
    title="Distribuição dos Resultados Finais na I Liga"
)

# Remover elementos desnecessários (top e right spines) para maior clareza visual
sns.despine(top=True, right=True)

# Ajustar layout
plt.tight_layout()

# Guardar figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")