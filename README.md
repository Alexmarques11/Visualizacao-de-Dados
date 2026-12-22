# Visualização de Dados — Parte I

Projeto de Programação para Visualização de Dados (MEI, IPCA, 2026/2027).
Junta os princípios do livro *Fundamentals of Data Visualization* (Claus O. Wilke)
com agentes de IA (LangChain + LangGraph + Gemini).

Dados: os 306 jogos da I Liga portuguesa 2025/26, do [football-data.co.uk](https://www.football-data.co.uk/portugalm.php).

## O que faz cada script

| Script | O que faz | Saída |
| --- | --- | --- |
| `src/01_dados.py` | Lê o CSV original, fica com 25 colunas, põe os nomes das equipas em português e cria `TotalGoals` e `GoalDiff` | `data/processed/liga.csv` |
| `src/02_parte1_fase1.py` | Fase 1: 4 figuras feitas à mão (estética, escala linear vs. log, paletas sequencial e divergente) | `figures/parte1_fase1/` |
| `src/03_parte1_fase1_agente.py` | Fase 1: o Gemini gera gráficos, um agente verifica as cores na imagem e a auditoria valida as paletas | `figures/parte1_fase1_agente/` |
| `src/04_parte1_fase2_agente.py` | Fase 2: o agente analisa o pedido, escolhe o tipo de gráfico pela cardinalidade das variáveis e verifica se foi usado | `figures/parte1_fase2_agente/` |

Os scripts dos agentes gravam também o código final de cada figura (`.py`) e um
`historico.json` com todas as tentativas, problemas encontrados e decisões.

## Agentes (`src/agentes/`)

| Ficheiro | Função |
| --- | --- |
| `perfil.py` | Tipo e cardinalidade de cada coluna |
| `grafo.py` | O grafo LangGraph e o gerador de código |
| `agente_cor.py` | Agente Gemini que vê a figura e avalia as cores |
| `auditoria_cor.py` | Regras de cor R1–R5 (Wilke, cap. 4) |
| `geometria.py` | Análise do pedido, escolha e verificação da geometria (Wilke, caps. 6–11) |

## Como correr

### 1. Chave do Gemini

Criar uma chave em [aistudio.google.com](https://aistudio.google.com) e copiar
`.env.example` para `.env`:

```
GEMINI_API_KEY=a_tua_chave
GEMINI_MODEL=gemini-3.5-flash-lite
```

Os scripts `01` e `02` não precisam da chave.

### 2a. Com Python (3.13)

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Mac/Linux
pip install -r requirements.txt

python src/01_dados.py
python src/02_parte1_fase1.py
python src/03_parte1_fase1_agente.py
python src/04_parte1_fase2_agente.py
```

### 2b. Com Docker

```
docker build -t projeto-pvd .
docker run --rm --env-file .env -v ./figures:/app/figures projeto-pvd
```

Corre os 4 scripts por ordem e grava as figuras na pasta `figures/`.
