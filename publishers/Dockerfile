# Dockerfile — Sitios socios simulados (servidor HTTP estático en Python)
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    PUBLISHERS_HOST=0.0.0.0

# requests no es necesario aquí; solo la stdlib de Python para servir archivos
WORKDIR /app

COPY publishers/ ./publishers/
COPY widget/ ./widget/

EXPOSE 5000

# Healthcheck: el agregador usa depends_on con condition: service_healthy
HEALTHCHECK --interval=5s --timeout=3s --retries=5 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/')" || exit 1

CMD ["python", "publishers/serve.py", "5000"]
