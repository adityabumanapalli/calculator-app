def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_calculate_saves_to_history(client):
    response = client.post("/api/calculate", json={"expression": "(2 + 3) * 4"})
    assert response.status_code == 201
    body = response.json()
    assert body["result"] == "20"
    assert body["expression"] == "(2 + 3) * 4"
    assert "id" in body and "created_at" in body

    history = client.get("/api/history").json()
    assert len(history) == 1
    assert history[0]["result"] == "20"


def test_history_is_newest_first_and_limited(client):
    for n in range(5):
        client.post("/api/calculate", json={"expression": f"{n} + 1"})

    history = client.get("/api/history", params={"limit": 3}).json()
    assert [item["result"] for item in history] == ["5", "4", "3"]


def test_invalid_expression_returns_400_and_is_not_saved(client):
    response = client.post("/api/calculate", json={"expression": "1 / 0"})
    assert response.status_code == 400
    assert response.json()["detail"] == "Cannot divide by zero"
    assert client.get("/api/history").json() == []


def test_empty_expression_is_rejected(client):
    response = client.post("/api/calculate", json={"expression": ""})
    assert response.status_code == 422


def test_clear_history(client):
    client.post("/api/calculate", json={"expression": "1 + 1"})
    response = client.delete("/api/history")
    assert response.status_code == 204
    assert client.get("/api/history").json() == []


def test_ui_is_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Calculator" in response.text
