"""仮の API が返す、決まった答え。

入力に含まれる言葉で答えを選ぶだけで、モデルは呼ばない。
本物のモデルにつないだら、このファイルは使わなくなる。
"""

from .schemas import ExplainResponse

# (入力に含まれていたら選ぶ言葉, 答え)。上から順に見て、最初に当たったものを返す。
_ANSWERS: list[tuple[tuple[str, ...], dict]] = [
    (
        ("sql injection", "sqlインジェクション", "sql インジェクション"),
        {
            "symptom": (
                "お店の裏にある顧客台帳に、検索欄から勝手な命令を書き込めてしまうかもしれない状態です。"
                "SQL インジェクション（入力欄の文字が、データベースへの命令として扱われてしまう弱点）の疑いがあります。"
            ),
            "if_left": "お客様の名前や注文が見られたり、書き換えられたり、消されたりするおそれがあります。",
            "urgency": "すぐ",
            "prescription": (
                "コーディング AI に次の文をそのまま渡してください。"
                "「検索などでデータベースに問い合わせる処理を、入力をそのまま SQL 文に連結せず、"
                "プレースホルダ（パラメータ化クエリ）を使う形に直して。直した箇所を一覧にして」"
                "自分で直せない場合は、作った人や開発会社に「SQL インジェクション対策（パラメータ化クエリ）」を頼んでください。"
            ),
        },
    ),
    (
        ("cross site scripting", "cross-site scripting", "xss", "クロスサイトスクリプティング"),
        {
            "symptom": (
                "お店の掲示板に、誰でも偽の貼り紙を貼れてしまうような状態です。"
                "XSS（クロスサイトスクリプティング：入力した文字が、画面の一部として動いてしまう弱点）の疑いがあります。"
            ),
            "if_left": "本物そっくりの偽の画面が出て、お客様がログイン情報を入力して盗まれるおそれがあります。",
            "urgency": "すぐ",
            "prescription": (
                "コーディング AI に次の文をそのまま渡してください。"
                "「利用者が入力した文字を画面に表示している箇所をすべて探して、HTML エスケープしてから表示するように直して。"
                "直した箇所を一覧にして」"
            ),
        },
    ),
    (
        ("content security policy", "csp"),
        {
            "symptom": (
                "お店の入口に「知らない業者の荷物は受け取らない」という張り紙がない状態です。"
                "CSP（コンテンツ・セキュリティ・ポリシー：どこから読み込んだものを動かしてよいかを決めるルール）が設定されていません。"
            ),
            "if_left": "ほかの弱点があったときに、外から持ち込まれたプログラムが動きやすくなります。",
            "urgency": "近いうちに",
            "prescription": (
                "コーディング AI に次の文をそのまま渡してください。"
                "「このサイトに Content-Security-Policy ヘッダーを設定して。実際に読み込んでいるドメインだけを許可し、"
                "ワイルドカード（*）は使わないで。設定後に表示が崩れていないか確認する手順も書いて」"
            ),
        },
    ),
    (
        ("server leaks", "x-powered-by", "server header", "version information"),
        {
            "symptom": (
                "お店の看板に、使っている金庫のメーカーと型番まで書いてあるような状態です。"
                "サーバーの種類や版（バージョン）が、外から見える形で出ています。"
            ),
            "if_left": "その版に知られた弱点があると、狙われやすくなります。これだけで何かが起きるわけではありません。",
            "urgency": "余裕があるとき",
            "prescription": (
                "コーディング AI に次の文をそのまま渡してください。"
                "「レスポンスヘッダーから Server や X-Powered-By などの、ソフトの種類や版が分かる情報を出さないように設定して」"
            ),
        },
    ),
]

_NOT_ENOUGH_INFO = {
    "symptom": (
        "いただいた内容だけでは、何が見つかったのかを判断できません。"
        "診断ツールの画面に出ているアラートの名前（例：「[Medium] Content Security Policy (CSP) Header Not Set」）を教えてください。"
    ),
    "if_left": "分からないまま放っておくと、急ぎの問題を見逃すおそれがあります。急ぎ具合は「要確認」です。",
    "urgency": "要確認",
    "prescription": (
        "診断ツールの結果から、アラートの名前・危険度（High／Medium／Low など）・見つかった URL の3つを書き写して、"
        "もう一度相談してください。"
    ),
}


def mock_answer(text: str) -> ExplainResponse:
    lowered = text.lower()
    for keywords, answer in _ANSWERS:
        if any(k in lowered for k in keywords):
            return ExplainResponse(**answer, mode="mock")
    return ExplainResponse(**_NOT_ENOUGH_INFO, mode="mock")
