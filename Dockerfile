# Imagem base: Python 3.13, versão leve
FROM python:3.13-slim

# Pasta de trabalho dentro do contentor
WORKDIR /app

# Instalar as bibliotecas primeiro (fica em cache se o código mudar)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar o resto do projeto (dados brutos + código)
COPY data/raw/ data/raw/
COPY src/ src/

# Gráficos sem janela (não há ecrã dentro do contentor)
ENV MPLBACKEND=Agg

# Correr o pipeline completo, por ordem
CMD ["sh", "-c", "python src/01_dados.py && python src/02_parte1_fase1.py && python src/03_parte1_fase1_agente.py && python src/04_parte1_fase2_agente.py"]