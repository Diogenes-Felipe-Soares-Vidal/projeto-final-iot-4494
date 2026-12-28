FROM python:3.11-slim

WORKDIR /app

# Cache de camadas: instala dependências antes de copiar o código
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Cria usuário não-root
RUN useradd -m -u 1000 appuser
COPY --chown=appuser:appuser . .

USER appuser
EXPOSE 8080

CMD ["gunicorn", "-b", "0.0.0.0:8080", "app:app"]
