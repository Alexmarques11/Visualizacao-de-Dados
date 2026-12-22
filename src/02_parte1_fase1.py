"""
02_parte1_fase1.py — Parte I, Fase 1: Mapeamento estético, escalas e cor

Gera 4 figuras a partir de data/processed/liga.csv:

    fig1_ataque_defesa.png       posição, forma, tamanho e cor (cap. 2)
    fig2_remates_top4_linear_vs_log.png  escala linear vs logarítmica (cap. 3)
    fig3_heatmap_sequencial.png  paleta sequencial (cap. 4)
    fig4_heatmap_divergente.png  paleta divergente (cap. 4)

Correr a partir da raiz do projeto:  python src/02_parte1_fase1.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap

#Configuração
ROOT = Path(__file__).resolve().parent.parent
DADOS = ROOT / "data" / "processed" / "liga.csv"
SAIDA = ROOT / "figures" / "parte1_fase1"

#Nomes das equipas corrigidos
NOMES = {
    "Sp Lisbon": "Sporting", "Porto": "FC Porto", "Benfica": "Benfica",
    "Sp Braga": "SC Braga", "Guimaraes": "Vitória SC", "Famalicao": "Famalicão",
    "Gil Vicente": "Gil Vicente", "Moreirense": "Moreirense",
    "Santa Clara": "Santa Clara", "Arouca": "Arouca", "Estoril": "Estoril",
    "Casa Pia": "Casa Pia", "Rio Ave": "Rio Ave", "Nacional": "Nacional",
    "Estrela": "Estrela Amadora", "Alverca": "Alverca", "Tondela": "Tondela",
    "AVS": "AVS",
}

# Paleta qualitativa para a zona da classificação
COR_ZONA = {"1.º a 3.º": "#257de0", "4.º a 15.º": "#a6a6a6", "16.º a 18.º": "#f47230"}

# Paleta sequencial
SEQUENCIAL = LinearSegmentedColormap.from_list(
    "azul_seq", ["#f4f8fe", "#9dc8f7", "#338ced", "#1757ac", "#0e3d7e"])

# Paleta divergente
DIVERGENTE = LinearSegmentedColormap.from_list(
    "vermelho_cinza_azul", ["#b3261e", "#ec4647", "#efefef", "#338ced", "#1757ac"])

# Estilo geral
sns.set_theme(style="whitegrid", context="notebook", font="DejaVu Sans")
plt.rcParams.update({
    "axes.edgecolor": "#999999", "grid.color": "#e5e5e5",
    "axes.titleweight": "bold", "axes.titlesize": 13,
    "savefig.dpi": 300, "savefig.bbox": "tight",
})


#Preparação
def carregar() -> pd.DataFrame:
    df = pd.read_csv(DADOS, parse_dates=["Date"])
    df["HomeTeam"] = df["HomeTeam"].replace(NOMES)
    df["AwayTeam"] = df["AwayTeam"].replace(NOMES)
    return df


def por_equipa(df: pd.DataFrame) -> pd.DataFrame:
    """Uma linha por equipa por jogo (cada jogo dá 2 linhas)."""
    casa = pd.DataFrame({
        "Equipa": df["HomeTeam"], "Local": "Casa",
        "Remates": df["HS"], "Golos": df["FTHG"], "Cantos": df["HC"],
        "Sofridos": df["FTAG"],
    })
    fora = pd.DataFrame({
        "Equipa": df["AwayTeam"], "Local": "Fora",
        "Remates": df["AS"], "Golos": df["FTAG"], "Cantos": df["AC"],
        "Sofridos": df["FTHG"],
    })
    t = pd.concat([casa, fora], ignore_index=True)
    t["Resultado"] = np.select(
        [t["Golos"] > t["Sofridos"], t["Golos"] == t["Sofridos"]],
        ["Vitória", "Empate"], "Derrota")
    return t


def ordem_classificacao(t: pd.DataFrame) -> list[str]:
    """Equipas ordenadas pela classificação final (pontos, depois diferença de golos)."""
    pontos = t["Resultado"].map({"Vitória": 3, "Empate": 1, "Derrota": 0})
    tabela = (t.assign(Pts=pontos, DG=t["Golos"] - t["Sofridos"])
                .groupby("Equipa")[["Pts", "DG", "Golos"]].sum()
                .sort_values(["Pts", "DG", "Golos"], ascending=False))
    return tabela.index.tolist()


#Figura 1 — Mapeamento estético: posição, forma, tamanho e cor
def tabela_equipas(t: pd.DataFrame, ordem: list[str]) -> pd.DataFrame:
    """Uma linha por equipa: golos por jogo, pontos, pontos em casa e fora, zona."""
    t = t.assign(Pts=t["Resultado"].map({"Vitória": 3, "Empate": 1, "Derrota": 0}))
    tab = t.groupby("Equipa").agg(
        Jogos=("Golos", "size"), Marcados=("Golos", "sum"),
        Sofridos=("Sofridos", "sum"), Pts=("Pts", "sum"))
    pts_local = t.pivot_table(index="Equipa", columns="Local", values="Pts", aggfunc="sum")
    tab["PtsCasa"], tab["PtsFora"] = pts_local["Casa"], pts_local["Fora"]

    tab["MarcadosJogo"] = tab["Marcados"] / tab["Jogos"]
    tab["SofridosJogo"] = tab["Sofridos"] / tab["Jogos"]
    tab["Posicao"] = [ordem.index(e) + 1 for e in tab.index]
    tab["Zona"] = pd.cut(tab["Posicao"], [0, 3, 15, 18], labels=list(COR_ZONA))
    tab["Onde pontua mais"] = np.where(tab["PtsCasa"] >= tab["PtsFora"],
                                       "Em casa", "Fora")
    return tab.sort_values("Posicao")


def fig1_equipas(t: pd.DataFrame, ordem: list[str]) -> None:
    tab = tabela_equipas(t, ordem)

    fig, ax = plt.subplots(figsize=(10, 7))

    #Médias da liga: dividem o gráfico em quatro quadrantes
    media_m, media_s = tab["MarcadosJogo"].mean(), tab["SofridosJogo"].mean()
    ax.axvline(media_m, color="#999999", linestyle="--", linewidth=1, zorder=0)
    ax.axhline(media_s, color="#999999", linestyle="--", linewidth=1, zorder=0)

    sns.scatterplot(
        data=tab, x="MarcadosJogo", y="SofridosJogo",
        hue="Zona", hue_order=list(COR_ZONA), palette=COR_ZONA,  #cor
        style="Onde pontua mais", markers={"Em casa": "o", "Fora": "^"},  #forma
        size="Pts", sizes=(60, 520),                              #tamanho
        edgecolor="white", linewidth=1, ax=ax, zorder=3,
    )

    #Nome de cada equipa ao lado do ponto
    #Algumas etiquetas mudam de lado para não se sobreporem
    deslocar = {"Casa Pia": (2, -20, "right"), "Rio Ave": (0, -22, "left"),
                "Alverca": (-10, 4, "right")}
    for equipa, r in tab.iterrows():
        dx, dy, ha = deslocar.get(equipa, (9, 4, "left"))
        ax.annotate(equipa, (r["MarcadosJogo"], r["SofridosJogo"]),
                    xytext=(dx, dy), textcoords="offset points", ha=ha,
                    fontsize=9, color="#333333")
    ax.set_xlim(tab["MarcadosJogo"].min() - 0.1, tab["MarcadosJogo"].max() + 0.25)

    ax.invert_yaxis()      #menos golos sofridos = melhor = mais acima
    ax.set_xlabel("Golos marcados por jogo")
    ax.set_ylabel("Golos sofridos por jogo com eixo invertido melhor defesa em cima")
    ax.set_title("Os três primeiros destacam-se no ataque e na defesa")
    ax.text(0.99, 0.02, "linhas tracejadas = média da liga", transform=ax.transAxes,
            ha="right", fontsize=8.5, color="#666666")
    leg = ax.legend(bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
    for txt in leg.get_texts():
        if txt.get_text() == "Pts":
            txt.set_text("Pontos")
    ax.text(0, -0.11, "Cada ponto é uma equipa (34 jogos). Tamanho = pontos na "
            "classificação final. Primeira Liga 2025/26",
            transform=ax.transAxes, fontsize=8, color="#666666")
    fig.savefig(SAIDA / "fig1_ataque_defesa.png")
    plt.close(fig)


#Figura 2 — Escala linear vs logarítmica
COR_RESULTADO_EQUIPA = {"Vitória": "#257de0", "Empate": "#a6a6a6",
                        "Derrota": "#f47230"}


def remates_top(df: pd.DataFrame, equipas: list[str]) -> pd.DataFrame:
    """Uma linha por jogo de cada equipa: remates dela ÷ remates do adversário."""
    casa = pd.DataFrame({
        "Equipa": df["HomeTeam"], "Razao": df["HS"] / df["AS"],
        "Resultado": df["FTR"].map({"H": "Vitória", "D": "Empate", "A": "Derrota"}),
    })
    fora = pd.DataFrame({
        "Equipa": df["AwayTeam"], "Razao": df["AS"] / df["HS"],
        "Resultado": df["FTR"].map({"A": "Vitória", "D": "Empate", "H": "Derrota"}),
    })
    jogos = pd.concat([casa, fora], ignore_index=True)
    return jogos[jogos["Equipa"].isin(equipas)].reset_index(drop=True)


def fig2_top4(df: pd.DataFrame, ordem: list[str]) -> None:
    """Razão de remates de cada jogo do top 4, em escala linear e logarítmica."""
    top = ordem[:4]
    jogos = remates_top(df, top)
    linha = {e: i for i, e in enumerate(top)}               #posição vertical
    rng = np.random.default_rng(42)                          #dispersão reprodutível
    jogos["y"] = jogos["Equipa"].map(linha) + rng.uniform(-0.25, 0.25, len(jogos))
    medianas = jogos.groupby("Equipa")["Razao"].median()

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5), sharey=True)

    for ax in (ax1, ax2):
        ax.axvline(1, color="#333333", linestyle="--", linewidth=1, zorder=1)
        for resultado, cor in COR_RESULTADO_EQUIPA.items():
            sel = jogos[jogos["Resultado"] == resultado]
            ax.scatter(sel["Razao"], sel["y"], s=42, color=cor, alpha=0.9,
                       edgecolor="white", linewidth=0.6, label=resultado, zorder=3)
        #Mediana de cada equipa: traço preto + valor
        for equipa, med in medianas.items():
            y = linha[equipa]
            ax.plot([med, med], [y - 0.35, y + 0.35], color="#222222",
                    linewidth=2.5, zorder=4)
        ax.set_xlabel("Remates da equipa ÷ remates do adversário")
        ax.grid(axis="y", visible=False)

    #Valor da mediana escrito no painel log
    for equipa, med in medianas.items():
        ax2.annotate(f"mediana {med:.1f}×".replace(".", ","),
                     (med, linha[equipa] - 0.35), xytext=(0, 4),
                     textcoords="offset points", ha="center", va="bottom",
                     fontsize=8.5, color="#222222")

    ax1.set_yticks(range(len(top)), top)
    ax1.set_ylim(len(top) - 0.5, -0.6)                     #1.º classificado em cima
    ax1.set_xlim(0, 11.5)

    ax2.set_xscale("log", base=2)
    ax2.set_xlim(1 / 5, 14)
    ax2.xaxis.set_major_locator(plt.FixedLocator([1/4, 1/2, 1, 2, 4, 8]))
    ax2.xaxis.set_major_formatter(plt.FixedFormatter(["1/4", "1/2", "1", "2", "4", "8"]))
    ax2.xaxis.set_minor_locator(plt.NullLocator())

    ax1.set_title("Escala linear: os jogos em que a equipa\n"
                  "rematou menos ficam espremidos entre 0 e 1")
    ax2.set_title("Escala logarítmica: «o dobro» e «metade»\n"
                  "ficam à mesma distância do 1")
    pontos, nomes = ax1.get_legend_handles_labels()
    fig.legend(pontos, nomes, loc="upper center", bbox_to_anchor=(0.5, 1.03),
               ncol=3, frameon=False, fontsize=10)
    ax1.text(0, -0.17, "Cada ponto é um jogo (34 por equipa). Traço preto = mediana. "
             "Linha tracejada = remates iguais. Top 4 da I Liga 2025/26. ",
             transform=ax1.transAxes, fontsize=8, color="#666666")
    fig.savefig(SAIDA / "fig2_remates_top4_linear_vs_log.png")
    plt.close(fig)


#Figuras 3 e 4 — Heatmaps casa × fora
def matriz(df: pd.DataFrame, coluna: str, ordem: list[str]) -> pd.DataFrame:
    return (df.pivot_table(index="HomeTeam", columns="AwayTeam",
                           values=coluna, aggfunc="first")
              .reindex(index=ordem, columns=ordem))


def _heatmap(m: pd.DataFrame, ax, **kwargs) -> None:
    sns.heatmap(m, ax=ax, square=True, linewidths=1, linecolor="white",
                annot=True, fmt=".0f", annot_kws={"size": 7}, **kwargs)
    ax.set_xlabel("Equipa visitante")
    ax.set_ylabel("Equipa da casa")
    ax.tick_params(axis="x", rotation=90)
    ax.tick_params(axis="both", length=0, labelsize=9)
    ax.grid(False)                     #sem grelha por cima das células
    ax.set_facecolor("#ffffff")        #diagonal (sem jogo) fica em branco


def fig3_sequencial(df: pd.DataFrame, ordem: list[str]) -> None:
    m = matriz(df, "FTHG", ordem)
    fig, ax = plt.subplots(figsize=(10, 9))
    _heatmap(m, ax, cmap=SEQUENCIAL, vmin=0,
             cbar_kws={"shrink": 0.6, "label": "Golos marcados pela equipa da casa"})
    ax.set_title("Golos marcados em casa, por adversário\n"
                 "(equipas ordenadas pela classificação final)")
    fig.savefig(SAIDA / "fig3_heatmap_sequencial.png")
    plt.close(fig)


def fig4_divergente(df: pd.DataFrame, ordem: list[str]) -> None:
    m = matriz(df, "GoalDiff", ordem)
    limite = np.nanmax(np.abs(m.values))           #escala simétrica em torno de 0
    fig, ax = plt.subplots(figsize=(10, 9))
    _heatmap(m, ax, cmap=DIVERGENTE, center=0, vmin=-limite, vmax=limite,
             cbar_kws={"shrink": 0.6,
                       "label": "Diferença de golos (casa − fora)"})
    ax.set_title("Diferença de golos em cada confronto\n"
                 "azul = vitória da casa · cinzento = empate · vermelho = vitória de fora")
    fig.savefig(SAIDA / "fig4_heatmap_divergente.png")
    plt.close(fig)


#Programa principal
def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)
    df = carregar()
    t = por_equipa(df)
    ordem = ordem_classificacao(t)

    fig1_equipas(t, ordem)
    fig2_top4(df, ordem)
    fig3_sequencial(df, ordem)
    fig4_divergente(df, ordem)  

    print(f"4 figuras guardadas em {SAIDA.relative_to(ROOT)}")
    print("Classificação usada para ordenar:", ", ".join(ordem))


if __name__ == "__main__":
    main()