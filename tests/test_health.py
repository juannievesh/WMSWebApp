import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_healthz(client):
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.content == b"ok"


@pytest.mark.django_db
def test_readyz(client):
    resp = client.get("/readyz")
    assert resp.status_code == 200

