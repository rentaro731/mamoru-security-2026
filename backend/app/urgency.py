"""急ぎ具合はモデルに判断させず、対応表で決める。

入力は ZAP のアラート「[High] SQL Injection」の形。名前で urgency_table.csv を引く。
1. 表で TORU さんが決めた名前 → その急ぎ具合
2. それ以外 → 入力の危険度（[High] など）を置き換える。同じアラートでも検査ごとに危険度が変わるので、表の既定値より入力を優先する
3. 入力に危険度が無い → 表の既定値
4. どれも無い → 「要確認」
表は data/make_urgency_table.py で ZAP 公式のアラート一覧から作る。
"""

import csv
import re
from functools import lru_cache
from pathlib import Path

from .schemas import Urgency

TABLE = Path(__file__).with_name("urgency_table.csv")
RISK_TO_URGENCY: dict[str, Urgency] = {
    "high": "すぐ",
    "medium": "近いうちに",
    "low": "余裕があるとき",
    "informational": "余裕があるとき",
    "info": "余裕があるとき",
}
_ALERT = re.compile(r"^\s*\[(?P<risk>[A-Za-z]+)\]\s*(?P<name>[^\n]+)")


@lru_cache(maxsize=1)
def _table() -> dict[str, dict]:
    with open(TABLE, encoding="utf-8", newline="") as f:
        return {r["alert_name"].strip().lower(): r for r in csv.DictReader(f)}


def parse_alert(text: str) -> tuple[str | None, str | None]:
    """「[High] SQL Injection」から (危険度, 名前) を取り出す。形が違えば (None, None)。"""
    m = _ALERT.match(text)
    if not m:
        return None, None
    return m.group("risk").lower(), m.group("name").strip()


def urgency_for(text: str) -> Urgency:
    risk, name = parse_alert(text)
    if name is None:
        # 「SQL Injection」だけの入力：1行目が表のアラート名と一致すれば名前として扱う
        first = text.strip().splitlines()[0].strip() if text.strip() else ""
        name = first or None
    row = _table().get(name.lower()) if name else None
    if row and row["decided_by"] == "TORU":
        return row["urgency"]
    if risk in RISK_TO_URGENCY:
        return RISK_TO_URGENCY[risk]
    if row:
        return row["urgency"]
    return "要確認"
