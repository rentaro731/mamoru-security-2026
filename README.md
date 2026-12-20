# 守る~セキュリティ2026~

セキュリティ診断の結果を、ITに詳しくないお店の人が読める言葉に直すアプリです。
「何が起きているか」「放置するとどうなるか」「制作会社に何を頼めばいいか」を、1つの画面で返します。

チームF「限界超えてけ！」（mega6778・ren・TORU）／ 第2回 ShipLab Hackathon

## できること

OWASP ZAP などの診断結果や、サーバー会社からのお知らせを貼ると、次の形で答えます。

| 見出し | 中身 |
|---|---|
| 症状 | 何が見つかったか |
| 放置すると | どうなるおそれがあるか |
| 急ぎ具合 | すぐ／近いうちに／余裕があるとき／要確認 |
| 処方箋 | 制作会社にそのまま渡せる依頼文 |
| 念のため | 「異常が見つからなかったことは、安全という意味ではありません」などの注意 |

## 仕組み

```
画面（React） → API（FastAPI） → 根拠を選ぶ（IPA・ZAP公式） → 9BのAI（llama.cpp・同じPCの中） → 画面
```

- 診断結果は、外のAIサービスに送りません。
- 急ぎ具合は、AIに決めさせず、対応表（`backend/app/urgency_table.csv`）から出します。
- AIは Qwen3.5-9B に、Adaption で学習させた差分（[zap-explainer-9b-v2](https://huggingface.co/st7bu/zap-explainer-9b-v2)・承認制）を足したものです。

## 動かし方（Mac）

用意するもの：Node.js、Python 3、llama.cpp、`Qwen3.5-9B-Q4_K_M.gguf`、学習した差分を gguf に変換した `v2_lora_f16.gguf`

```
# 1. AI
llama-server -m Qwen3.5-9B-Q4_K_M.gguf --lora v2_lora_f16.gguf --host 127.0.0.1 --port 8131 -c 8192 -np 1 --jinja -ngl 99

# 2. API（別のターミナル）
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
MAMORU_MODE=model uvicorn app.main:app --port 8000

# 3. 画面（別のターミナル）
cd frontend
npm install
npm run dev
```

http://localhost:5173 を開きます。AIなしで画面だけ試す時は、2の `MAMORU_MODE=model` を外すと、決まった答えを返します。

## 学習前と学習後の比較

同じ25問を3回ずつ、同じ根拠と設定で比べました。

| | 学習前 | 学習後（採用） |
|---|---|---|
| 自動採点（19問×3回・228点満点） | 197点 | 197点 |
| 別のAI（Gemma 4 12B）による言い過ぎの指摘（75件中） | 18件 | 2件 |
| 【放置すると】で「分かりません」（75件中） | 5件 | 43件 |

## 気をつけること

- 弱点：被害の大きさを「分かりません」と答えることが、学習前より増えています。
- 比較に使った問題のうち19問は、数字や日付を変えた近い文が学習データに入っています。一度も見ていないのは6問です。
- このアプリの答えだけで、サイトが安全かどうかは判断できません。
- 診断は、練習用アプリ（OWASP Juice Shop）か、自分が管理するサイトにだけ行ってください。
