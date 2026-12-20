"""守る~セキュリティ2026~ の答えを作る部分（API に差し込む用・標準ライブラリだけ）。

  from mamoru_llm import explain
  r = explain("[High] SQL Injection\\nEvidence: ...", urgency="すぐ")
  r -> {"symptom":..., "risk":..., "urgency":..., "prescription":..., "note":..., "raw":..., "ref_key":...}

前提：同じPCで llama-server が 127.0.0.1:8131 で動いていること（ネットには出ない）。
  llama-server -m Qwen3.5-9B-Q4_K_M.gguf --lora v2_lora_f16.gguf --host 127.0.0.1 --port 8131 -c 8192 -np 1 --jinja -ngl 99
急ぎ具合はモデルに決めさせず、渡された値（megaさんの表）をそのまま使う。
【念のため】の文は、モデルに選ばせず、ここで入れる。
"""
import hashlib, json, os, re, sqlite3, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REFS = json.load(open(os.path.join(HERE, "rag_refs.json"), encoding="utf-8"))
CARDS = json.load(open(os.path.join(HERE, "check_cards.json"), encoding="utf-8"))
URL = os.environ.get("MAMORU_LLM_URL", "http://127.0.0.1:8131/v1/chat/completions")

NOTE_ZAP = "異常が見つからなかったことは、安全という意味ではありません。"
NOTE_NOTICE = "このお知らせだけで、サイト全体が安全かどうかは分かりません。"

PROMPT = """あなたは、Webサイトの検査結果を、ITに詳しくない店主に短く伝える係です。
下の「診断結果」と「根拠」だけを使ってください。

書き方：
- 短く、まっすぐ。前置き・あいさつ・くり返しは書かない。
- 【症状】【放置すると】は、それぞれ1文。
- 【処方箋】は、制作会社にそのまま渡せる依頼文を「」に入れて、2文まで。根拠の文を写さない。対策の名前（プレースホルダ・HttpOnly など）は入れる。
- 「まず確かめること」があれば、【処方箋】の1文目にする。
- 分からないこと（ログインに使うものか、など）は決めつけず、【放置すると】も「もし〜なら」で書く。
- 診断結果に無い被害・数字を足さない。「必ず」とも「被害は起きない」とも言い切らない。
- 「乗っ取り」「情報漏れ」「顧客情報」などの被害は、根拠に書いてある時だけ書く。書いていなければ「どんな被害になるかは、このお知らせからは分からない」と書く。
- 日本語だけで書く。
- 専門用語には、短いたとえを1つだけ添えてよい。

出力（この3つの見出しだけ）：
【症状】
【放置すると】
【処方箋】「」

診断結果：
{zap}

根拠：
{ref}
"""

def ref_key(inp):
    m = re.match(r"\s*\[(?:High|Medium|Low|Informational)\]\s*(.+)", inp)
    if m:
        return m.group(1).splitlines()[0].strip()
    if "メンテナンス" in inp: return "MAINT"
    if "PHP" in inp and ("作業は不要" in inp or "実施いたしました" in inp): return "PHP_DONE"
    for k in ("WAF", "CVE", "CVSS"):
        if k in inp: return k
    if "PHP" in inp and ("サポート" in inp or "終了" in inp): return "PHP"
    return ""

def _section(text, name, nxt):
    m = re.search(rf"【{name}】(.*?)(?=【(?:{nxt})】|\Z)", text, re.S)
    return m.group(1).strip() if m else ""

CACHE_DB = os.environ.get("MAMORU_DB", os.path.join(HERE, "mamoru_log.sqlite3"))
VERSION = "v9.2"  # 指示文・カード・根拠を変えたら上げる（古い使い回しを無効にする）

def _cache():
    c = sqlite3.connect(CACHE_DB)
    c.execute("CREATE TABLE IF NOT EXISTS cache(k TEXT PRIMARY KEY, raw TEXT)")
    return c

def _norm(inp):
    """使い回しのキー：危険度・アラート名・見つかった場所（URLの ? より前と param 名）。数字の揺れは無視。"""
    first = inp.strip().splitlines()[0]
    urls = [u.split("?")[0] for u in re.findall(r"https?://\S+", inp)]
    params = re.findall(r"param:\s*(\w+)", inp)
    if not first.startswith("["):
        return inp.strip()
    return "|".join([first] + sorted(set(urls)) + sorted(set(params)))

def _fix_reversed(text):
    """SQLの依頼文で、まれに条件が逆になる（「つないでいない場合は、プレースホルダを使って直す」）。正しい向きに直す。"""
    return re.sub(r"(つな(?:いで|げて)い)ない(場合|なら|とき)(?=[^。]*プレースホルダ)", r"\1る\2", text)

def explain(inp, urgency, timeout=120, use_cache=True):
    key = ref_key(inp)
    ref = REFS.get(key, "（なし）")
    if key in CARDS:
        ref = f"［今わかること・まず確かめること］\n{CARDS[key]}\n\n{ref}"
    msgs = [{"role": "user", "content": PROMPT.replace("{zap}", inp).replace("{ref}", ref)}]
    if os.environ.get("MAMORU_SYSTEM_FILE"):  # 学習済みモデル(LoRA)を試す時だけ。学習時の指示文を system に入れる
        msgs.insert(0, {"role": "system", "content": open(os.environ["MAMORU_SYSTEM_FILE"], encoding="utf-8").read()})
    body = {"messages": msgs,
            "temperature": 0.7, "top_p": 0.8, "max_tokens": 500,
            "chat_template_kwargs": {"enable_thinking": False}}
    ck = hashlib.sha256(f"{VERSION}|{_norm(inp)}".encode()).hexdigest()
    hit = _cache().execute("SELECT raw FROM cache WHERE k=?", (ck,)).fetchone() if use_cache else None
    if hit:
        raw, cached = hit[0], True
    else:
        req = urllib.request.Request(URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = json.load(r)["choices"][0]["message"]["content"] or ""
        raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.S).strip()
        cached = False
        if use_cache:
            c = _cache(); c.execute("INSERT OR REPLACE INTO cache VALUES(?,?)", (ck, raw)); c.commit()
    is_zap = bool(re.match(r"\s*\[(?:High|Medium|Low|Informational)\]", inp))
    return {
        "symptom": _section(raw, "症状", "放置すると|処方箋"),
        "risk": re.sub(r"（急ぎ具合：[^）]*）", "", _section(raw, "放置すると", "処方箋")).strip(),
        "urgency": urgency,
        "prescription": _fix_reversed(_section(raw, "処方箋", "念のため")),
        "note": NOTE_ZAP if is_zap else NOTE_NOTICE,
        "ref_key": key,
        "ref": ref,
        "cached": cached,
        "needs_review": (not cached) and (urgency == "すぐ" or key not in REFS or key not in CARDS),
        "raw": raw,
    }

def to_text(r):
    """採点用：今の4見出しの形に戻す。"""
    return (f"【症状】{r['symptom']}\n【放置すると】{r['risk']}（急ぎ具合：{r['urgency']}）\n"
            f"【処方箋】{r['prescription']}\n【念のため】{r['note']}")
