# backend（仮の API）

いまは**決まった答えを返すだけの仮の API** です。モデルは呼びません。
本物のモデルにつないでも、画面からの呼び方と返ってくる形は変わりません。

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

仮の答えが用意してあるのは SQL Injection／XSS／CSP／サーバーの版が見える、の4種類です。
それ以外を送ると「要確認」の答え（アラート名などを教えてください）が返ります。

## テスト

```
pip install -r requirements-dev.txt
python -m pytest -q
```
