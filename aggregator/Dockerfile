# Dockerfile — Agregador Radar Cultural (Django)
# Construye la imagen del backend para despliegue local o en servidor.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=radar_api.settings

WORKDIR /app

# Dependencias del sistema (psycopg necesita libpq)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Dependencias de Python
COPY requirements.txt requirements-dev.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt -r requirements-dev.txt

# Código de la aplicación
COPY . .

# Variables por defecto (sobrescribibles por entorno)
ENV DATABASE_URL=sqlite:////app/db.sqlite3 \
    DEBUG=True \
    DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1 \
    DJANGO_SECRET_KEY=change-me-in-production \
    DJANGO_CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000

# Migraciones y recolección de estáticos (se ejecutan en entrypoint si se desea)
RUN python manage.py collectstatic --noinput 2>/dev/null || true

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
