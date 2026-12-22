"""
04_parte1_fase2_agente.py — Parte I, Fase 2: o agente escolhe o tipo de gráfico

Os pedidos dizem O QUE mostrar, nunca o tipo de gráfico. Para cada pedido, o grafo:
  1. analisa o pedido com o Gemini (que colunas e que tarefa);
  2. escolhe a geometria pelas regras de cardinalidade (ex.: 18 categorias -> dot plot);
  3. gera o código com essa geometria e executa-o;
  4. verifica se o código usou a geometria escolhida;
  5. o agente de cor vê a figura e as regras auditam as cores;
  6. se houver problemas, devolve-os ao Gemini para reescrever, no máximo 3 tentativas.

    Entrada : data/processed/liga.csv
    Saída   : figures/parte1_fase2_agente/*.png
              figures/parte1_fase2_agente/historico.json  (decisões e tentativas)

Correr a partir da raiz do projeto:  python src/04_parte1_fase2_agente.py
"""

import json
from pathlib import Path

import pandas as pd

from agentes.grafo import criar_grafo, criar_llm
from agentes.perfil import perfilar, perfil_texto

ROOT = Path(__file__).resolve().parent.parent
DADOS = ROOT / "data" / "processed" / "liga.csv"
SAIDA = ROOT / "figures" / "parte1_fase2_agente"

#Pedidos ao agente: dizem o que mostrar, o agente decide o gráfico.
#O comentário de cada pedido diz o que se espera que o agente escolha.
PEDIDOS = {
    "pontos_por_resultado":
        "Mostra quantos jogos terminaram em cada resultado (FTR).",
        # 3 categorias -> o agente deve escolher barras

    "golos_por_equipa":
        "Compara o total de golos marcados em casa por cada equipa (HomeTeam, FTHG).",
        # 18 categorias -> deve escolher um dot plot ordenado

    "confrontos":
        "Mostra os golos marcados (FTHG) em cada confronto entre equipa da casa "
        "(HomeTeam) e equipa visitante (AwayTeam).",
        # 18 × 18 = 306 combinações -> deve escolher um heatmap

    "distribuicao_golos":
        "Mostra como se distribui o total de golos por jogo (TotalGoals).",
        # 1 quantitativa -> histograma ou densidade

    "remates_por_equipa":
        "Compara a distribuição dos remates em casa (HS) entre as equipas (HomeTeam).",
        # quantitativa × categórica com 18 grupos -> boxplot

    "golos_por_resultado":
        "Compara a distribuição do total de golos por jogo (TotalGoals) entre "
        "os resultados finais (FTR).",
        # quantitativa × categórica com 3 grupos -> curvas de densidade

    "resultados_por_equipa":
        "Mostra como se repartem os resultados finais (FTR) dentro de cada "
        "equipa da casa (HomeTeam).",
        # proporções de 18 × 3 = 54 combinações -> treemap
}


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DADOS, parse_dates=["Date"])
    perfil = perfilar(df)

    grafo = criar_grafo(criar_llm(), com_geometria=True)
    resultados = {}

    for nome, pedido in PEDIDOS.items():
        print(f"\n=== {nome} ===")
        final = grafo.invoke({
            "pedido": pedido,
            "perfil": perfil,
            "perfil_txt": perfil_texto(perfil),
            "dados": str(DADOS),
            "figura": str(SAIDA / f"{nome}.png"),
        })
        resultados[nome] = {
            "pedido": pedido,
            "aprovado": final.get("aprovado", False),
            "analise": final.get("analise", {}),
            "geometria": final.get("geometria", ""),
            "motivo": final.get("motivo", ""),
            "tentativas": final["tentativas"],
            "historico": final["historico"],
        }
        # Guarda também o código final, para ser reproduzível sem o LLM
        (SAIDA / f"{nome}.py").write_text(final["codigo"], encoding="utf-8")

    (SAIDA / "historico.json").write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nResumo")
    for nome, r in resultados.items():
        estado = "aprovado" if r["aprovado"] else "REJEITADO"
        print(f"  {nome:25s} {r['geometria']:22s} {estado:10s} em {r['tentativas']} tentativa(s)")


if __name__ == "__main__":
    main()
