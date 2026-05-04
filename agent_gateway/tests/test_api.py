from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_query_returns_aggregated_result() -> None:
    response = client.post("/query", json={"query": "北京天气怎么样，帮我查一下出行建议"})

    assert response.status_code == 200
    data = response.json()
    assert data["query"] == "北京天气怎么样，帮我查一下出行建议"
    assert "weather" in data["selected_tools"]
    assert "search" in data["selected_tools"]
    assert data["success"] is True
    assert data["partial_success"] is False
    assert len(data["results"]) >= 2


def test_tools_endpoint_lists_registry() -> None:
    response = client.get("/tools")

    assert response.status_code == 200
    names = {tool["name"] for tool in response.json()}
    assert {"weather", "search", "calculator"} <= names
