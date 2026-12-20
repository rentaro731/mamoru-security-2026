from app.urgency import parse_alert, urgency_for


def test_parse_alert():
    assert parse_alert("[High] SQL Injection\nEvidence: GET http://x/?q=1") == ("high", "SQL Injection")
    assert parse_alert("ログイン画面が不安です") == (None, None)


def test_toru_decision_wins_over_scan_risk():
    # External Redirect は検査結果では High だが、TORU さんの判断は「近いうちに」
    assert urgency_for("[High] External Redirect\nEvidence: GET http://x/redirect") == "近いうちに"
    # Application Error Disclosure は検査結果 Low でも「近いうちに」
    assert urgency_for("[Low] Application Error Disclosure") == "近いうちに"


def test_name_match_ignores_case_and_spaces():
    assert urgency_for("[Medium]   missing anti-clickjacking header  ") == "余裕があるとき"


def test_other_alerts_follow_scan_risk():
    # 表で TORU さんが決めていないものは、入力の危険度をそのまま置き換える
    assert urgency_for("[High] Path Traversal") == "すぐ"
    assert urgency_for("[Medium] Directory Browsing") == "近いうちに"
    assert urgency_for("[Informational] Information Disclosure - Suspicious Comments") == "余裕があるとき"


def test_unknown_alert_uses_scan_risk():
    assert urgency_for("[Low] まだ一覧に無いアラート") == "余裕があるとき"


def test_name_only_uses_table_default():
    # 危険度なしで ZAP のアラート名だけ → 表の既定値
    assert urgency_for("SQL Injection") == "すぐ"
    assert urgency_for("Directory Browsing\nEvidence: GET http://x/ftp") == "近いうちに"
    # ZAP の正式名でない略称は表に無いので「要確認」
    assert urgency_for("XSS") == "要確認"


def test_no_risk_and_unknown_is_needs_check():
    assert urgency_for("サーバー会社から脆弱性に対応しましたと連絡が来た") == "要確認"
