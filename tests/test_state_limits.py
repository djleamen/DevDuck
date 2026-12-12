import importlib

from fastapi.testclient import TestClient

import devduck.api.vapi_webhook as vapi_webhook

HEADERS = {"X-DevDuck-Token": "api-token"}


def _reload(monkeypatch, history_limit="3", context_limit="2"):
    monkeypatch.setenv("DEVDUCK_API_TOKEN", "api-token")
    monkeypatch.delenv("DEVDUCK_VAPI_WEBHOOK_TOKEN", raising=False)
    monkeypatch.setenv("DEVDUCK_HISTORY_LIMIT", history_limit)
    monkeypatch.setenv("DEVDUCK_CONTEXT_STORE_LIMIT", context_limit)
    return importlib.reload(vapi_webhook)


def test_history_keeps_only_the_most_recent_entries(monkeypatch):
    module = _reload(monkeypatch)

    with TestClient(module.app) as client:
        for _ in range(5):
            client.post("/listening/toggle", headers=HEADERS)

        body = client.get("/history", headers=HEADERS).json()

    assert body["count"] == 3
    assert isinstance(body["history"], list)
    # Five toggles alternate listening/stopped; the last three survive.
    assert [entry["event"] for entry in body["history"]] == ["listening", "stopped", "listening"]


def test_history_clear_still_works_with_a_bounded_history(monkeypatch):
    module = _reload(monkeypatch)

    with TestClient(module.app) as client:
        client.post("/listening/toggle", headers=HEADERS)
        client.post("/history/clear", headers=HEADERS)
        assert client.get("/history", headers=HEADERS).json()["count"] == 0


def _store(client, snippet_id, context):
    return client.post(
        "/store_context",
        json={"name": "store_context", "parameters": {"snippet_id": snippet_id, "context": context}},
        headers=HEADERS,
    )


def _retrieve(client, snippet_id):
    return client.post(
        "/retrieve_context",
        json={"name": "retrieve_context", "parameters": {"snippet_id": snippet_id}},
        headers=HEADERS,
    )


def test_context_store_evicts_the_least_recently_written_entry(monkeypatch):
    module = _reload(monkeypatch)

    with TestClient(module.app) as client:
        _store(client, "a", "1")
        _store(client, "b", "2")
        _store(client, "a", "1b")  # rewriting "a" makes "b" the oldest
        _store(client, "c", "3")

        assert _retrieve(client, "b").status_code == 404
        assert _retrieve(client, "a").json()["context"] == "1b"
        assert _retrieve(client, "c").json()["context"] == "3"

    assert len(module.app_state.context_store) == 2
