# Contributing

1. Fork the repository and create a feature branch.
2. Install dev dependencies: `pip install -r requirements-dev.txt`
3. Run checks: `make check` and `make test`
4. For Docker: copy `.env.example` to `.env`, set `DJANGO_SECRET_KEY`, then `make docker-up`
5. Open a pull request with a short description of the change and any new env vars or migrations.
