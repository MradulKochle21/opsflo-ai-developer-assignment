from fastapi.testclient import TestClient

import app as web

client = TestClient(web.app)


def test_pages_and_complaints_work_without_an_llm():
    assert client.get("/").status_code == 200
    created = client.post("/api/complaints", json={"complaint": "Belt is slipping"})
    assert created.json()["classified_by"] == "rules"
    assert client.get("/api/complaints").json() == [created.json()]


def test_errors_are_readable():
    assert client.post("/api/complaints", json={"complaint": " "}).status_code == 422
    assert client.post("/api/tools", json={"query": "8 hours at 1500"}).status_code == 502


def test_rate_limit(monkeypatch):
    monkeypatch.setattr(web, "REQUESTS_PER_MINUTE", 1)
    web._recent_requests.clear()
    codes = [client.post("/api/complaints", json={"complaint": "Belt"}).status_code for _ in range(2)]
    web._recent_requests.clear()
    assert codes == [200, 429]
