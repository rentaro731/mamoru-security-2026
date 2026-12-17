from typing import Literal

from pydantic import BaseModel, Field

# 4欄目は毎回この文で固定（ブループリントの決まり）
REMINDER = "異常が見つからなかったことは、安全という意味ではありません。"

Urgency = Literal["すぐ", "近いうちに", "余裕があるとき", "要確認"]


class ExplainRequest(BaseModel):
    text: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="診断ツールの結果（ZAP のアラートなど）か、不安に思っていることの質問",
    )


class ExplainResponse(BaseModel):
    symptom: str = Field(..., description="【症状】何が見つかったのか")
    if_left: str = Field(..., description="【放置すると】何が起きうるか")
    urgency: Urgency = Field(..., description="急ぎ具合（3段階。判断できないときは「要確認」）")
    prescription: str = Field(..., description="【処方箋】コーディング AI にそのまま渡せる修正指示")
    reminder: str = Field(REMINDER, description="【念のため】固定の一文")
    mode: Literal["mock", "model"] = Field(..., description="mock＝決まった答え、model＝学習したモデルの答え")
