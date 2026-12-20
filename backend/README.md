# backend（API）

答えの出どころは、環境変数 `MAMORU_MODE` で切り替えます。画面からの呼び方と返ってくる形は、どちらでも同じです。

| MAMORU_MODE | 答え | 要るもの |
|---|---|---|
| `mock`（既定） | 決まった答え（`app/mock_answers.py`） | なし |
| `model` | TORU さんの `app/llm/mamoru_llm.py` が、モデルに書かせた答え | 同じ PC で llama-server が 127.0.0.1:8131 で動いていること |

## モデルにつなぐ（MAMORU_MODE=model）

1. llama-server を立てる（学習済みの v2 を使う）

   ```
   llama-server -m Qwen3.5-9B-Q4_K_M.gguf --lora v2_lora_f16.gguf --host 127.0.0.1 --port 8131 -c 8192 -np 1 --jinja -ngl 99
   ```

2. API を model で立てる

   ```
   # Mac
   MAMORU_MODE=model uvicorn app.main:app --port 8000
   # Windows (PowerShell)
   $env:MAMORU_MODE="model"; uvicorn app.main:app --port 8000
   ```

3. http://localhost:8000/api/health が `{"status":"ok","mode":"model"}` を返せば OK。

- llama-server を別の場所で動かすときは、環境変数 `MAMORU_LLM_URL` に `http://ホスト:ポート/v1/chat/completions` を入れます。
- モデルにつながらないとき・答えに見出しが無いときは **503** を返します（決まった答えには戻しません。モデルが動いているように見えてしまうため）。
- 返す形は画面に合わせて名前を変えています：`risk` → `if_left`、`note` → `reminder`。
- 【念のため】（`reminder`）は、ZAP の結果なら「異常が見つからなかったことは…」、お知らせなどなら「このお知らせだけで…」になります（mamoru_llm.py が決める）。
- 答えは `app/llm/mamoru_log.sqlite3` に保存して使い回します（同じアラート・同じ場所なら2回目はモデルを呼ばない）。git には入れません。
- `app/llm/` の3ファイル（mamoru_llm.py・rag_refs.json・check_cards.json）は TORU さんの版そのままです。新しい版が来たら上書きします。

## 急ぎ具合

**急ぎ具合（`urgency`）は、どちらのモードでも**モデルに決めさせず、対応表 `app/urgency_table.csv` で決めます（`app/urgency.py` の `urgency_for`）。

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

- `reminder` は【念のため】欄の固定の一文です。mock では毎回この文、model ではお知らせなどへの答えのとき「このお知らせだけで、サイト全体が安全かどうかは分かりません。」になります。
- 点数や％は返しません。
- `mode` が `mock` のあいだは決まった答えです。モデルにつないだら（MAMORU_MODE=model）`model` になります。

仮の答えの文が用意してあるのは SQL Injection／XSS／CSP／サーバーの版が見える、の4種類です。
それ以外を送ると「アラート名などを教えてください」の文が返ります（急ぎ具合は上の表のとおり）。

## テスト

```
pip install -r requirements-dev.txt
python -m pytest -q
```
