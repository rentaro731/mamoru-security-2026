"""守る〜セキュリティ2026〜 の API。

いまは仮の API（MOCK）で、決まった答えを返すだけ。
本物のモデルにつなぐときは /api/explain の中身だけを差し替える。画面側の呼び方は変わらない。
"""

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .mock_answers import mock_answer
from .schemas import ExplainRequest, ExplainResponse
from .urgency import urgency_for

app = FastAPI(title="mamoru-security-2026 API", version="0.1.0")

# 画面（Vite の開発サーバー）から呼べるようにする。別の場所から呼ぶときは
# 環境変数 ALLOWED_ORIGINS にカンマ区切りで足す。
_default_origins = "http://localhost:5173,http://127.0.0.1:5173"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", _default_origins).split(",") if o.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "mode": "mock"}


@app.post("/api/explain", response_model=ExplainResponse)
def explain(req: ExplainRequest) -> ExplainResponse:
    answer = mock_answer(req.text)
    # 急ぎ具合は答えの中身（モデル）でなく、対応表で決める（urgency.py）。
    return answer.model_copy(update={"urgency": urgency_for(req.text)})
