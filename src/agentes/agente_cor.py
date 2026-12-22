"""
agente_cor.py — Agente de verificação das cores (corre ANTES da auditoria)

Um agente Gemini olha para a FIGURA gerada (imagem PNG) e para o código,
e responde em JSON:

  - mapeamentos: para cada variável pintada pela cor, que coluna é,
    que paleta foi usada e de que tipo é a paleta
    (qualitativa / sequencial / divergente / arco-íris);
  - adequado: se as cores servem os dados;
  - problemas: o que está mal, em frases curtas.

Se o agente falhar (erro da API, JSON inválido), o grafo continua:
a auditoria por regras corre na mesma.
"""

import base64
from pathlib import Path

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.output_parsers import JsonOutputParser

TIPOS_PALETA = {"qualitativa", "sequencial", "divergente", "arco-íris"}

PROMPT_SISTEMA = """És um revisor de visualização de dados que segue o capítulo 4
("Color scales") do livro "Fundamentals of Data Visualization" de Claus O. Wilke.
A tua única tarefa é avaliar o USO DA COR numa figura. Não comentes títulos,
eixos ou tipo de gráfico.

Princípios:
- Variável categórica -> paleta qualitativa (cores distintas, sem ordem).
- Variável quantitativa -> paleta sequencial (um tom, de claro a escuro).
- Valores com um ponto neutro (ex.: 0) -> paleta divergente centrada nesse ponto.
- Paletas arco-íris (jet, rainbow...) não devem ser usadas.
- No máximo cerca de 8 cores qualitativas distintas.
- As cores devem distinguir-se bem umas das outras na imagem.

Responde APENAS com um objeto JSON, sem texto à volta, neste formato:
{
  "mapeamentos": [
    {"coluna": "<nome da coluna>", "paleta": "<nome ou descrição>",
     "tipo_paleta": "qualitativa|sequencial|divergente|arco-íris"}
  ],
  "adequado": true,
  "problemas": ["<frase curta>", "..."]
}
Se a figura não usa cor para representar dados, devolve mapeamentos vazio,
adequado true e problemas vazio."""

PROMPT_UTILIZADOR = """Perfil das colunas do dataset:
{perfil}

Código que gerou a figura:
```python
{codigo}
```

A imagem da figura segue em anexo. Avalia o uso da cor."""


def _imagem_base64(caminho: str) -> str | None:
    p = Path(caminho)
    if not p.exists():
        return None
    return base64.b64encode(p.read_bytes()).decode("ascii")


def _normalizar(resposta: dict) -> dict:
    """Garante que a resposta tem o formato esperado, mesmo que o LLM falhe nalgum campo."""
    mapeamentos = []
    for m in resposta.get("mapeamentos") or []:
        if not isinstance(m, dict):
            continue
        tipo = str(m.get("tipo_paleta", "")).strip().lower().replace("arco iris", "arco-íris")
        mapeamentos.append({
            "coluna": str(m.get("coluna", "")).strip(),
            "paleta": str(m.get("paleta", "")).strip(),
            "tipo_paleta": tipo if tipo in TIPOS_PALETA else "desconhecida",
        })
    problemas = [str(p).strip() for p in (resposta.get("problemas") or []) if str(p).strip()]
    adequado = bool(resposta.get("adequado", not problemas)) and not problemas
    return {"mapeamentos": mapeamentos, "adequado": adequado, "problemas": problemas}


def criar_agente_cor(llm):
    """Devolve a função verificar(codigo, perfil_txt, figura) -> dict."""
    parser = JsonOutputParser()

    def verificar(codigo: str, perfil_txt: str, figura: str) -> dict:
        texto = PROMPT_UTILIZADOR.format(perfil=perfil_txt, codigo=codigo)
        conteudo = [{"type": "text", "text": texto}]
        imagem = _imagem_base64(figura)
        if imagem:
            conteudo.append({"type": "image_url",
                             "image_url": f"data:image/png;base64,{imagem}"})

        mensagens = [SystemMessage(PROMPT_SISTEMA), HumanMessage(content=conteudo)]
        try:
            resposta = llm.invoke(mensagens)
            return {**_normalizar(parser.parse(resposta.text)), "erro": ""}
        except Exception as e:
            #Não bloqueia o grafo, a auditoria por regras corre na mesma
            return {"mapeamentos": [], "adequado": True, "problemas": [],
                    "erro": f"{type(e).__name__}: {e}"}

    return verificar
