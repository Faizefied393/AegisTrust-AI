from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "up"


def test_empty_prompt_rejected():
    response = client.post(
        "/scan",
        json={"text": "", "tool": "general"}
    )

    assert response.status_code == 422