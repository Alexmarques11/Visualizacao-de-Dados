import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Configurações do estilo Wilke (fundo limpo, sem molduras desnecessárias)
sns.set_theme(style="white", font="sans-serif")
fig, ax = plt.subplots(figsize=(6, 4.5))

# Mapear as legendas de FTR para termos mais intuitivos em português
traducao_ftr = {"H": "Vitória Casa", "D": "Empate", "A": "Vitória Fora"}
df["Resultado"] = df["FTR"].map(traducao_ftr)

# Ordem lógica para os resultados
ordem_resultados = ["Vitória Casa", "Empate", "Vitória Fora"]

# Paleta qualitativa adequada (Cores neutras/consistentes para categorias)
# Usando um azul único ou tons coesos para categorias não ordenadas quantitativamente
cor_base = "#2b5c8f"

# Criar o gráfico de barras
sns.countplot(
    data=df,
    x="Resultado",
    order=ordem_resultados,
    color=cor_base,
    ax=ax,
    width=0.5,
)

# Remover molduras superior e direita (princípio de Wilke)
sns.despine(top=True, right=True)

# Adicionar rótulos nas barras para facilitar a leitura exata dos valores
for p in ax.patches:
    altura = p.get_height()
    if altura > 0:
        ax.annotate(
            f"{int(altura)}",
            (p.get_x() + p.get_width() / 2.0, altura),
            ha="center",
            va="bottom",
            fontsize=10,
            color="#333333",
            xytext=(0, 3),
            textcoords="offset points",
        )

# Títulos e rótulos dos eixos em português
ax.set_title("Distribuição dos Resultados dos Jogos (FTR)", fontsize=12, pad=15, loc="left", fontweight="bold")
ax.set_xlabel("Resultado Final", fontsize=10, labelpad=10)
ax.set_ylabel("Número de Jogos", fontsize=10, labelpad=10)

# Ajustar limites do eixo Y para dar espaço aos rótulos
ax.set_ylim(0, ax.get_ylim()[1] * 1.15)

# Guardar a figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")