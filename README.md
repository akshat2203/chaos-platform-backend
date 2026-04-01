# Chaos Platform

[![CI](https://github.com/OWNER/REPO/actions/workflows/ci.yml/badge.svg)](https://github.com/OWNER/REPO/actions/workflows/ci.yml)

API-driven **chaos engineering** playground for HTTP load testing, synthetic failures, and middleware-based chaos injection—structured for **Docker**, **nginx**, and future **AI** analysis on stored metrics.

## Features

- **REST API** (`/api/test/`, `/api/test/config/`) — run load tests against arbitrary URLs with optional scenario presets (`payment_failure`, `slow_db`, `timeout`).
- **Persistence** — `TestRun` records in the database + JSON Lines under `logs/`.
- **Chaos middleware** — DB-backed `ChaosConfig` for random latency and synthetic 5xx (skipped for `/api/`, `/admin/`, `/static/`, `/health/` by default).
- **Operations** — `/health/` (liveness) and `/health/ready/` (DB readiness) for orchestrators and load balancers.
- **Settings** — `DJANGO_ENV=development|production`, Postgres via `DATABASE_URL`, secrets via environment variables.

## Repository layout

```
chaos_platform_backend/
├── chaos_platform/          # Django project (settings package, urls, wsgi)
│   └── settings/            # base.py, development.py, production.py
├── api/                     # DRF: chaos test endpoints
├── chaos/                   # ChaosConfig model + middleware
├── tester/                  # Engine + TestRun + JSON logging
├── analyzer/                # AI placeholder (future)
├── docker/
│   └── nginx/               # Reverse proxy config
├── scripts/
│   └── docker-entrypoint.sh # migrate then exec CMD
├── Dockerfile               # Production image (Gunicorn + WhiteNoise)
├── Dockerfile.dev           # Dev image (runserver)
├── docker-compose.yml       # Postgres + web + nginx
├── docker-compose.dev.yml   # SQLite + runserver (quick loop)
├── Makefile
├── requirements.txt
├── requirements-dev.txt
└── .github/workflows/ci.yml
```

## Quick start (local)

```bash
cd chaos_platform_backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
cp .env.example .env               # optional; for Docker below
python manage.py migrate
python manage.py runserver
```

- API: `http://127.0.0.1:8000/api/test/` (POST JSON — see **API** below)
- Admin: `http://127.0.0.1:8000/admin/`
- Health: `http://127.0.0.1:8000/health/`

## Docker (production-style stack)

1. **Create env file** (required for compose — `DJANGO_SECRET_KEY` must be set):

   ```bash
   cp .env.example .env
   # Edit .env: set DJANGO_SECRET_KEY to a long random string
   ```

2. **Start** Postgres + Gunicorn + nginx:

   ```bash
   docker compose up --build
   ```

3. **Open** the app (default published port **8080**):

   - `http://localhost:8080/api/test/`
   - `http://localhost:8080/health/`

Override the host port with `HTTP_PORT` in `.env`.

### Dev-only Compose (SQLite + runserver)

```bash
docker compose -f docker-compose.dev.yml up --build
```

## Environment variables

| Variable | Purpose |
|----------|---------|
| `DJANGO_ENV` | `development` (default) or `production` |
| `DJANGO_SECRET_KEY` | **Required** in production / Docker web service |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated hosts (include `nginx`, `web` in Docker) |
| `DATABASE_URL` | Postgres URL; if unset, SQLite `db.sqlite3` is used (e.g. `postgres://user:pass@db:5432/chaos`) |
| `CHAOS_JSON_LOG_PATH` | Optional path for JSON Lines test logs |
| `CHAOS_MIDDLEWARE_ENABLED` | `true`/`false` — master switch for chaos middleware |
| `DJANGO_USE_TLS` | Set to `true` when HTTPS is used (enables secure session/CSRF cookies) |
| `DJANGO_SECURE_SSL_REDIRECT` | Set to `true` to redirect HTTP→HTTPS (when terminating TLS at proxy) |
| `POSTGRES_*` | Used by `docker-compose.yml` for the database service |

## API (summary)

**POST `/api/test/`**

```json
{
  "url": "https://example.com",
  "requests": 50,
  "timeout": 2.0,
  "failure_rate": 0.1,
  "random_delay": true,
  "chaos_enabled": false,
  "scenario": "slow_db"
}
```

**POST `/api/test/config/`**

```json
{
  "chaos_enabled": true,
  "apis": [
    { "url": "https://example.com", "requests": 20 }
  ]
}
```

## Development

```bash
make install-dev
make migrate
make test
make check
```

See [CONTRIBUTING.md](CONTRIBUTING.md).

## CI

GitHub Actions (`.github/workflows/ci.yml`) runs `manage.py check`, migrations, **pytest**, and builds the Docker image.

Replace `OWNER/REPO` in the badge at the top of this file after you create the GitHub repository.

## Push to GitHub

From the project root:

```bash
cd chaos_platform_backend
git init
git add .
git commit -m "Initial commit: Chaos Platform Django backend"
```

Create an empty repository on GitHub (no README/license if you already have them locally), then:

```bash
git branch -M main
git remote add origin https://github.com/YOUR_USER/YOUR_REPO.git
git push -u origin main
```

Or with [GitHub CLI](https://cli.github.com/):

```bash
gh auth login
gh repo create YOUR_REPO --private --source=. --remote=origin --push
```

## License

MIT — see [LICENSE](LICENSE).
