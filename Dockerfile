# Chaos Platform — production-style image (Gunicorn + collectstatic)
FROM python:3.12-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    DJANGO_ENV=production

WORKDIR /app

# libpq for psycopg2
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq5 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

COPY . .

RUN chmod +x /app/scripts/docker-entrypoint.sh

# collectstatic loads settings; production requires a secret (overridden at runtime).
ENV DJANGO_SECRET_KEY=collectstatic-build-only-not-for-runtime

RUN mkdir -p /app/logs /app/staticfiles \
    && python manage.py collectstatic --noinput

EXPOSE 8000

ENTRYPOINT ["/app/scripts/docker-entrypoint.sh"]
CMD ["gunicorn", "chaos_platform.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--threads", "2", "--timeout", "120"]
