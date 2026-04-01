import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_health_live(client):
    r = client.get("/health/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


@pytest.mark.django_db
def test_health_ready(client):
    r = client.get("/health/ready/")
    assert r.status_code == 200
    assert r.json()["status"] == "ready"
