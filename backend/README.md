# backend（仮の API）

いまは**決まった答えを返すだけの仮の API** です。モデルは呼びません。
本物のモデルにつないでも、画面からの呼び方と返ってくる形は変わりません。

**急ぎ具合（`urgency`）だけは本物です。** 答えの文ではなく、対応表 `app/urgency_table.csv` で決めます（`app/urgency.py` の `urgency_for`）。

1. TORU さんが決めた13のアラート → その急ぎ具合（入力の危険度より優先）
2. それ以外 → 入力の危険度を置き換え（High→すぐ、Medium→近いうちに、Low・Informational→余裕があるとき）
3. 危険度が無くても、1行目が ZAP のアラート名（例「SQL Injection」）なら → 表の既定値
4. それ以外（「XSS」のような略称や、ふつうの文章）→ 要確認

表は ZAP 公式のアラート一覧（695種類）から `data/make_urgency_table.py` で作っています。

## 接続先

- 画面からは `http://localhost:8000/api/explain` を呼びます（`frontend/src/api/explain.ts` と同じ）。
- API と画面を同じ PC で動かす前提です。別の PC から呼ぶときは、URL と環境変数 `ALLOWED_ORIGINS` を変えます。

## 動かし方

```
cd backend
python -m venv .venv
.venv\Scripts\activate        # Mac は source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

- 動作確認：http://localhost:8000/api/health
- 試せる画面：http://localhost:8000/docs
- 画面（Vite、http://localhost:5173）から呼べるように CORS を開けてあります。

## 呼び方

`POST /api/explain`

```json
{ "text": "[Medium] Content Security Policy (CSP) Header Not Set" }
```

返ってくる形：

```json
{
  "symptom": "【症状】の中身",
  "if_left": "【放置すると】の中身",
  "urgency": "すぐ | 近いうちに | 余裕があるとき | 要確認",
  "prescription": "【処方箋】の中身",
  "reminder": "異常が見つからなかったことは、安全という意味ではありません。",
  "mode": "mock"
}
```

- `reminder` は毎回この一文で固定です（【念のため】欄）。
- 点数や％は返しません。
- `mode` が `mock` のあいだは決まった答えです。モデルにつないだら `model` になります。

仮の答えの文が用意してあるのは SQL Injection／XSS／CSP／サーバーの版が見える、の4種類です。
それ以外を送ると「アラート名などを教えてください」の文が返ります（急ぎ具合は上の表のとおり）。

## テスト

```
pip install -r requirements-dev.txt
python -m pytest -q
```
