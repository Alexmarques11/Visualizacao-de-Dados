import matplotlib.pyplot as plt
import pandas as pd
import squarify

# Ler os dados
df = pd.read_csv(DADOS, parse_dates=["Date"])

# Calcular a contagem de resultados (FTR) por equipa da casa (HomeTeam)
hierarquia = (
    df.groupby(["HomeTeam", "FTR"])
    .size()
    .reset_index(name="Count")
    .sort_values(by=["HomeTeam", "Count"], ascending=[True, False])
)

# Mapear os resultados para português para melhor legibilidade
mapa_ftr = {"H": "Vitória (Casa)", "D": "Empate", "A": "Vitória (Fora)"}
hierarquia["FTR_Label"] = hierarquia["FTR"].map(mapa_ftr)
hierarquia["Label"] = hierarquia["HomeTeam"] + "\n(" + hierarquia["FTR_Label"] + ")\n" + hierarquia["Count"].astype(str)

# Definir paleta de cores qualitativa baseada no FTR para manter consistência
# H: azul/verde, D: cinzento, A: laranja/vermelho (ou usar cores neutras e distintas)
cores_dict = {"Vitória (Casa)": "#2b5c8f", "Empate": "#b2b2b2", "Vitória (Fora)": "#d95f02"}
hierarquia["Color"] = hierarquia["FTR_Label"].map(cores_dict)

# Configurar a figura seguindo o estilo limpo de Claus Wilke
fig, ax = plt.subplots(figsize=(14, 10))

# Criar o treemap
squarify.plot(
    sizes=hierarquia["Count"],
    label=hierarquia["Label"],
    color=hierarquia["Color"],
    alpha=0.85,
    ax=ax,
    edgecolor="white",
    linewidth=1.5,
)

# Remover eixos e moldura
ax.axis("off")

# Título informativo e limpo
plt.title(
    "Distribuição dos Resultados Finais (FTR) por Equipa da Casa (HomeTeam)",
    fontsize=16,
    pad=20,
    weight="bold",
    loc="left",
)

# Guardar figura
plt.savefig(FIGURA, dpi=200, bbox_inches="tight")