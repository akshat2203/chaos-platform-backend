.PHONY: install install-dev migrate run test check docker-build docker-up docker-down clean

install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements-dev.txt

migrate:
	python manage.py migrate

run:
	python manage.py runserver

test:
	pytest

check:
	python manage.py check

docker-build:
	docker compose build

docker-up:
	test -f .env || cp .env.example .env
	docker compose up --build -d

docker-down:
	docker compose down

clean:
	rm -rf staticfiles .pytest_cache __pycache__ .coverage
