"""
03_parte1_fase1_agente.py — Parte I, Fase 1: geração de gráficos com agentes

Para cada pedido, o grafo LangGraph:
  1. gera o código do gráfico com o Gemini (cadeia LangChain);
  2. executa o código;
  3. audita as escalas de cor;
  4. se houver erro ou problemas, devolve-os ao Gemini para reescrever, no máximo 3 tentativas.

    Entrada : data/processed/liga.csv
    Saída   : figures/parte1_fase1_agente/*.png
              figures/parte1_fase1_agente/historico.json  (todas as tentativas)

Correr a partir da raiz do projeto:  python src/03_parte1_fase1_agente.py
"""

import json
from pathlib import Path

import pandas as pd

from agentes.grafo import criar_grafo, criar_llm
from agentes.perfil import perfilar, perfil_texto

ROOT = Path(__file__).resolve().parent.parent
DADOS = ROOT / "data" / "processed" / "liga.csv"
SAIDA = ROOT / "figures" / "parte1_fase1_agente"

#Pedidos ao agente. O último pede de propósito uma paleta errada,
#para demonstrar que a auditoria a rejeita e o agente corrige.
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
        # quantitativa × categórica com 18 grupos -> boxplot, violin ou ridgeline
}


def main() -> None:
    SAIDA.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(DADOS, parse_dates=["Date"])
    perfil = perfilar(df)

    grafo = criar_grafo(criar_llm())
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
        print(f"  {nome:25s} {estado:10s} em {r['tentativas']} tentativa(s)")


if __name__ == "__main__":
    main()
