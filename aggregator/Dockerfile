# Dockerfile — Agregador Radar Cultural (Django)
# Construye la imagen del backend para despliegue local o en servidor.
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=radar_api.settings

WORKDIR /app

# Dependencias del sistema (solo las necesarias para SQLite + compilación)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Dependencias de Python
# requirements-dev.txt está pinado por uv; lo instalamos solo si existe
COPY requirements.txt ./
RUN pip install --upgrade pip && pip install -r requirements.txt

# Código de la aplicación
COPY . .

# Crear .env desde el ejemplo si no fue copiado (necesario para django-environ)
RUN test -f .env || cp .env.example .env
RUN mkdir -p /app/data

# Variables por defecto (sobrescribibles por docker-compose environment:)
ENV DATABASE_URL=sqlite:////app/data/db.sqlite3 \
    DEBUG=True \
    DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,aggregator \
    DJANGO_SECRET_KEY=change-me-in-production \
    DJANGO_CSRF_TRUSTED_ORIGINS=http://127.0.0.1:8000,http://localhost:8000,http://127.0.0.1:5000,http://localhost:5000

# Estáticos: se recolectan en build (no hay DB necesaria)
RUN python manage.py collectstatic --noinput 2>/dev/null || true

EXPOSE 8000

# migrate + runserver se ejecutan en docker-compose command (con DB ya montada)
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
