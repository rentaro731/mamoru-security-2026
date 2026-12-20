"""MAMORU_MODE=model のテスト。llama-server の代わりに、決まった答えを返す偽のサーバーを立てる。"""

import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from fastapi.testclient import TestClient

from app.llm import mamoru_llm
from app.main import app

client = TestClient(app)

FAKE_ANSWER = "【症状】検索の入力でサーバーがエラーを返した。\n【放置すると】もし台帳への命令として扱われているなら、中身を読まれるおそれがある。\n【処方箋】「検索処理で、入力をSQL文に文字列でつないでいないか確かめてください。プレースホルダで書き直してください。」"


class _FakeLlama(BaseHTTPRequestHandler):
    requests: list = []
    answer = FAKE_ANSWER

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        _FakeLlama.requests.append(body)
        out = json.dumps({"choices": [{"message": {"content": _FakeLlama.answer}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(out)

    def log_message(self, *args):
        pass


@pytest.fixture
def fake_llama(monkeypatch, tmp_path):
    server = HTTPServer(("127.0.0.1", 0), _FakeLlama)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    _FakeLlama.requests = []
    _FakeLlama.answer = FAKE_ANSWER
    monkeypatch.setenv("MAMORU_MODE", "model")
    monkeypatch.setattr(mamoru_llm, "URL", f"http://127.0.0.1:{server.server_port}/v1/chat/completions")
    monkeypatch.setattr(mamoru_llm, "CACHE_DB", str(tmp_path / "cache.sqlite3"))
    yield _FakeLlama
    server.shutdown()


def test_health_says_model(fake_llama):
    assert client.get("/api/health").json() == {"status": "ok", "mode": "model"}


def test_model_answer_is_mapped_to_screen_fields(fake_llama):
    r = client.post("/api/explain", json={"text": "[High] SQL Injection\nEvidence: GET /search?q=apple"})
    assert r.status_code == 200
    body = r.json()
    assert body["mode"] == "model"
    assert body["symptom"] == "検索の入力でサーバーがエラーを返した。"
    assert body["if_left"].startswith("もし台帳への命令")
    assert body["prescription"].startswith("「検索処理で")
    assert body["reminder"] == mamoru_llm.NOTE_ZAP
    # 急ぎ具合は表の値（モデルに決めさせない）
    assert body["urgency"] == "すぐ"
    # TORU さんの根拠（対応表とカード）がモデルに渡っている
    prompt = fake_llama.requests[0]["messages"][0]["content"]
    assert "まず確かめること" in prompt
    assert "SQL Injection" in prompt


def test_notice_gets_notice_reminder(fake_llama):
    body = client.post("/api/explain", json={"text": "WAF の設定を変更しました。お客様の作業は不要です。"}).json()
    assert body["reminder"] == mamoru_llm.NOTE_NOTICE
    assert body["urgency"] == "要確認"


def test_same_alert_is_reused_from_cache(fake_llama):
    text = "[Medium] Content Security Policy (CSP) Header Not Set\nURL: https://example.test/a?x=1"
    client.post("/api/explain", json={"text": text})
    client.post("/api/explain", json={"text": text.replace("x=1", "x=2")})
    assert len(fake_llama.requests) == 1


def test_empty_model_answer_is_503(fake_llama):
    fake_llama.answer = "すみません、分かりません。"
    r = client.post("/api/explain", json={"text": "[Low] Cookie No HttpOnly Flag"})
    assert r.status_code == 503


def test_model_down_is_503_not_mock(monkeypatch, tmp_path):
    monkeypatch.setenv("MAMORU_MODE", "model")
    monkeypatch.setattr(mamoru_llm, "URL", "http://127.0.0.1:9/v1/chat/completions")  # だれも待っていない
    monkeypatch.setattr(mamoru_llm, "CACHE_DB", str(tmp_path / "cache.sqlite3"))
    r = client.post("/api/explain", json={"text": "[High] SQL Injection"})
    assert r.status_code == 503
    assert "モデルにつながりません" in r.json()["detail"]
