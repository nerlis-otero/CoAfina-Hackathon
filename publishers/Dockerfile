# Dockerfile — Sitios socios simulados (servidor HTTP estático en Python)
FROM python:3.11-slim

WORKDIR /app

COPY publishers/ ./publishers/

EXPOSE 5000

CMD ["python", "publishers/serve.py", "5000"]
