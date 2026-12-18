"""守る〜セキュリティ2026〜 の API。

環境変数 MAMORU_MODE で答えの出どころを切り替える。画面側の呼び方は変わらない。
  mock（既定）：決まった答えを返す（mock_answers.py）。モデルは要らない。
  model       ：TORU さんの mamoru_llm.py でモデル（llama-server）に答えを書かせる。
"""

import os

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .mock_answers import mock_answer
from .model_answers import ModelUnavailable, model_answer
from .schemas import ExplainRequest, ExplainResponse
from .urgency import urgency_for

app = FastAPI(title="mamoru-security-2026 API", version="0.2.0")

# 画面（Vite の開発サーバー）から呼べるようにする。別の場所から呼ぶときは
# 環境変数 ALLOWED_ORIGINS にカンマ区切りで足す。
_default_origins = "http://localhost:5173,http://127.0.0.1:5173"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", _default_origins).split(",") if o.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def _mode() -> str:
    return "model" if os.getenv("MAMORU_MODE", "mock").strip().lower() == "model" else "mock"


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok", "mode": _mode()}


@app.post("/api/explain", response_model=ExplainResponse)
def explain(req: ExplainRequest) -> ExplainResponse:
    # 急ぎ具合は答えの中身（モデル）でなく、対応表で決める（urgency.py）。
    urgency = urgency_for(req.text)
    if _mode() == "model":
        try:
            return model_answer(req.text, urgency)
        except ModelUnavailable as e:
            # 決まった答えに黙って戻すと、モデルが動いているように見えてしまうのでエラーにする。
            raise HTTPException(status_code=503, detail=f"モデルにつながりません：{e}") from e
    return mock_answer(req.text).model_copy(update={"urgency": urgency})
