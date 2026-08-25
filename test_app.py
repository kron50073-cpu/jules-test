import pytest
import os
import sys
from fastapi.testclient import TestClient

# Ensure python path includes codebase directories
sys.path.append(os.path.abspath(os.path.dirname(__file__)))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "django_backend")))

import django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from analytics.models import TargetUrl, ClickEvent
from fastapi_app.main import app

client = TestClient(app)


@pytest.mark.django_db
def test_django_models():
    target, _ = TargetUrl.objects.get_or_create(name="google", url="https://google.com")
    assert target.name == "google"
    assert target.url == "https://google.com"

    event = ClickEvent.objects.create(target=target, source="test")
    assert event.target == target
    assert event.source == "test"


def test_fastapi_index_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert "Quantum Portal" in response.text
    assert "Launch Google" in response.text


def test_fastapi_launch_endpoint_fallback():
    response = client.post("/api/v1/launch", json={"target_name": "google"})
    assert response.status_code == 200
    data = response.json()
    assert "url" in data
    assert data["url"] == "https://google.com"


def test_fastapi_stats_endpoint():
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert "analytics" in data
