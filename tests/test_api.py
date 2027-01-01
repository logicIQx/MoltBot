"""API tests for health, validation, and status-check persistence."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_root_identifies_enzybot(client: TestClient) -> None:
    response = client.get("/api/")
    assert response.status_code == 200
    body = response.json()
    assert body["app"] == "EnzyBot"
    assert body["short_name"] == "NZ Bot"
    assert body["message"] == "EnzyBot API"


def test_health_ok_when_store_pings(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "app": "EnzyBot",
        "database": "ok",
    }


def test_create_and_list_status_checks(client: TestClient) -> None:
    created = client.post("/api/status", json={"client_name": "  nova  "})
    assert created.status_code == 200
    payload = created.json()
    assert payload["client_name"] == "nova"
    assert payload["id"]
    assert payload["timestamp"]

    listed = client.get("/api/status")
    assert listed.status_code == 200
    items = listed.json()
    assert len(items) == 1
    assert items[0]["id"] == payload["id"]
    assert items[0]["client_name"] == "nova"


def test_rejects_blank_client_name(client: TestClient) -> None:
    response = client.post("/api/status", json={"client_name": "   "})
    assert response.status_code == 422


def test_rejects_missing_client_name(client: TestClient) -> None:
    response = client.post("/api/status", json={})
    assert response.status_code == 422


def test_newest_status_check_is_listed_first(client: TestClient) -> None:
    client.post("/api/status", json={"client_name": "first"})
    client.post("/api/status", json={"client_name": "second"})
    items = client.get("/api/status").json()
    assert [item["client_name"] for item in items] == ["second", "first"]
