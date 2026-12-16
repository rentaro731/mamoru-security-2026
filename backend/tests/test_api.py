import re

from fastapi.testclient import TestClient

from app.main import app
from app.schemas import REMINDER

client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok", "mode": "mock"}


def test_known_alert_returns_four_fields():
    r = client.post("/api/explain", json={"text": "[Medium] Content Security Policy (CSP) Header Not Set"})
    assert r.status_code == 200
    body = r.json()
    assert body["urgency"] == "余裕があるとき"  # TORU さんが決めた急ぎ具合（対応表）
    assert body["reminder"] == REMINDER
    assert body["mode"] == "mock"
    for key in ("symptom", "if_left", "prescription"):
        assert body[key]


def test_high_alert_is_urgent():
    r = client.post("/api/explain", json={"text": "[High] SQL Injection\nEvidence: GET /search?q=apple"})
    assert r.json()["urgency"] == "すぐ"


def test_unknown_input_asks_for_more():
    r = client.post("/api/explain", json={"text": "診断した。何か出た。よく分からない。"})
    body = r.json()
    assert body["urgency"] == "要確認"
    assert body["reminder"] == REMINDER


def test_no_score_in_answers():
    for text in ("CSP", "XSS", "SQL Injection", "X-Powered-By", "なにか"):
        body = client.post("/api/explain", json={"text": text}).json()
        joined = "".join(body[k] for k in ("symptom", "if_left", "prescription"))
        assert not re.search(r"\d+\s*(点|%|％)", joined), text
        assert "安全です" not in joined and "大丈夫です" not in joined, text


def test_empty_text_is_rejected():
    r = client.post("/api/explain", json={"text": ""})
    assert r.status_code == 422


def test_cors_allows_vite_dev_server():
    r = client.options(
        "/api/explain",
        headers={"Origin": "http://localhost:5173", "Access-Control-Request-Method": "POST"},
    )
    assert r.headers.get("access-control-allow-origin") == "http://localhost:5173"


def test_urgency_comes_from_table():
    cases = {
        # TORU さんが決めた名前は、入力の危険度より表が優先
        "[Low] Cookie No HttpOnly Flag": "近いうちに",
        "[High] External Redirect": "近いうちに",
        # それ以外は入力の危険度を置き換える
        "[Medium] Sub Resource Integrity Attribute Missing": "近いうちに",
        "[Informational] Modern Web Application": "余裕があるとき",
        # ZAP の形でない入力は「要確認」
        "診断した。何か出た。": "要確認",
    }
    for text, want in cases.items():
        assert client.post("/api/explain", json={"text": text}).json()["urgency"] == want, text
