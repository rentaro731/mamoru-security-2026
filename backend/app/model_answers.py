"""モデルの答え（MAMORU_MODE=model のとき）。

TORU さんの mamoru_llm.explain を呼び、返ってきた形を画面の形（ExplainResponse）に合わせる。
  risk → if_left、note → reminder
急ぎ具合はモデルに決めさせず、urgency.py の表の値を渡す。
"""

from .schemas import ExplainResponse


class ModelUnavailable(Exception):
    """モデル（llama-server）につながらない、または答えが空。"""


def model_answer(text: str, urgency: str) -> ExplainResponse:
    from .llm import mamoru_llm  # mock のときは読み込まない

    try:
        r = mamoru_llm.explain(text, urgency)
    # OSError＝つながらない・時間切れ（urllib の例外はこの仲間）
    # ValueError・KeyError・IndexError・TypeError＝返ってきた JSON の形が違う
    except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
        raise ModelUnavailable(str(e)) from e

    if not (r["symptom"] or r["risk"] or r["prescription"]):
        raise ModelUnavailable("モデルの答えに見出しがありません")

    return ExplainResponse(
        symptom=r["symptom"],
        if_left=r["risk"],
        urgency=urgency,
        prescription=r["prescription"],
        reminder=r["note"],
        mode="model",
    )
