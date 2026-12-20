import pytest

from app.llm.mamoru_llm import _fix_reversed

# 実際に v2 が出した文（1・2行目）と、触ってはいけない文
CASES = [
    ("つなげていない場合は、プレースホルダを用いて修正", "つなげている場合は、プレースホルダを用いて修正"),
    ("つないでいない場合は、プレースホルダを用いて実装", "つないでいる場合は、プレースホルダを用いて実装"),
    ("つないでいないか確かめてください。つないでいる場合は、プレースホルダを使う", None),
    ("つないでいない場合は、修正は不要です。プレースホルダは今のままで", None),
    ("つないでいないか確かめてください。その上で、プレースホルダを使う", None),
]


@pytest.mark.parametrize("before,after", CASES)
def test_fix_reversed(before, after):
    assert _fix_reversed(before) == (after or before)
