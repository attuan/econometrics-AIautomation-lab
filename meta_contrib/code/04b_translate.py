"""正解づけ用の80本の題目と要旨に、日本語訳を付ける（読む助け。正解は英語の原文で判断する）。

- 訳は gpt-5.5-2026-04-23（判定の gpt-6-luna とは別のモデル）。判定の答えは使わない・渡さない。
- 入力: data/derived/label_sheet.csv
- 出力: data/derived/translations_ja.jsonl（openalex_id, title_ja, abstract_ja）。git に入れない（要旨の派生物）
- 使い方: python3 code/04b_translate.py && python3 code/04_label_tool.py
"""
import csv, json, os, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.envload import load_env  # noqa: E402
from lib.textnorm import normalize  # noqa: E402

load_env()
MODEL = "gpt-5.5-2026-04-23"
INSTR = ("Translate the title and abstract of this economics/econometrics paper into natural Japanese. "
         "Translate faithfully: do not add, remove, soften or strengthen any claim, and do not add explanations. "
         "Keep the tone of the original (if it is promotional or hedged, keep that). For key technical terms, "
         "give the English term in parentheses at first use. Return JSON with keys title_ja and abstract_ja only.")
OUT = ROOT / "data/derived/translations_ja.jsonl"


def call(title, abstract, tries=6):
    body = json.dumps({"model": MODEL, "instructions": INSTR,
                       "input": "Paper (JSON): " + json.dumps({"title": title, "abstract": abstract}, ensure_ascii=False),
                       "text": {"format": {"type": "json_object"}}}).encode()
    for i in range(tries):
        req = urllib.request.Request("https://api.openai.com/v1/responses", data=body, headers={
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                res = json.load(r)
            txt = "".join(c.get("text", "") for o in res.get("output", []) if o.get("type") == "message" for c in o.get("content", []))
            return json.loads(txt)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(2 ** i * 2); continue
            raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}")
        except (urllib.error.URLError, json.JSONDecodeError):
            if i < tries - 1:
                time.sleep(2 ** i * 2); continue
            raise


def main():
    rows = list(csv.DictReader(open(ROOT / "data/derived/label_sheet.csv")))
    done = set()
    if OUT.exists():
        done = {json.loads(l)["openalex_id"] for l in open(OUT)}
    todo = [r for r in rows if r["openalex_id"] not in done]
    print(f"{len(rows)} 本中、訳が要るのは {len(todo)} 本", flush=True)
    with ThreadPoolExecutor(8) as ex, open(OUT, "a") as f:
        for r, res in zip(todo, ex.map(lambda r: call(normalize(r["title"]), normalize(r["abstract"])), todo)):
            f.write(json.dumps({"openalex_id": r["openalex_id"], "title_ja": res.get("title_ja", ""),
                                "abstract_ja": res.get("abstract_ja", "")}, ensure_ascii=False) + "\n")
    print("完了", flush=True)


if __name__ == "__main__":
    main()
