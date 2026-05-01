import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_webhook_invalid_signature():
    response = client.post(
        "/webhooks/github",
        json={"action": "opened"},
        headers={
            "X-GitHub-Event": "pull_request",
            "X-Hub-Signature-256": "sha256=invalidsignature",
        },
    )
    assert response.status_code == 401


def test_review_engine_returns_list():
    from app.reviewer.engine import review_diff

    mock_response = '[{"path": "src/Foo.java", "line": 10, "category": "Null Safety", "severity": "high", "body": "Potential null pointer"}]'

    with patch("app.reviewer.engine.client") as mock_client:
        mock_client.chat.completions.create.return_value.choices[0].message.content = mock_response
        result = review_diff("fake diff content")

    assert isinstance(result, list)
    assert result[0]["path"] == "src/Foo.java"


def test_review_engine_handles_bad_json():
    from app.reviewer.engine import review_diff

    with patch("app.reviewer.engine.client") as mock_client:
        mock_client.chat.completions.create.return_value.choices[0].message.content = "not valid json"
        result = review_diff("fake diff content")

    assert result == []
