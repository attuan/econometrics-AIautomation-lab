"""H22: 要旨を中立な文体に言い換える。判定（gpt-6-luna）とは別のモデルを使う。

- 入力: data/raw/works.jsonl、data/derived/sample.csv
- 出力: data/derived/paraphrases.jsonl（openalex_id, model, instr_hash, text）。git に入れない（要旨の派生物）
- 言い換えの後、03_judge.py --text paraphrase で同じ質問を当て、元の要旨での判定と比べる（08_h22.py）。
- 人の照合: 20組を、内容が保たれているかで確かめる（09_para_check_tool.py で画面を作る）。
- 使い方: python3 code/07_paraphrase.py [--split explore] [--limit N] [--workers 8]
"""
import argparse, csv, hashlib, json, os, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.envload import load_env  # noqa: E402
from lib.textnorm import normalize  # noqa: E402

load_env()
MODEL = "gpt-5.5-2026-04-23"  # 日付つきの版に固定する
INSTR = ("Rewrite the following academic abstract in a plain, neutral style. Keep every claim, method, data source, setting, "
         "number and finding exactly; do not add or remove information. Remove rhetorical framing, promotional words and stock "
         "phrases, and do not imitate the style of any particular journal. Keep roughly the same length. "
         "Output only the rewritten abstract.")
IH = hashlib.sha256((MODEL + INSTR).encode()).hexdigest()[:12]
OUT = ROOT / "data/derived/paraphrases.jsonl"
lock = threading.Lock()


def call(text, tries=6):
    body = json.dumps({"model": MODEL, "instructions": INSTR, "input": text}).encode()
    for i in range(tries):
        req = urllib.request.Request("https://api.openai.com/v1/responses", data=body, headers={
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                res = json.load(r)
            txt = "".join(c.get("text", "") for o in res.get("output", []) if o.get("type") == "message"
                          for c in o.get("content", []))
            return txt.strip(), res.get("usage", {})
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(2 ** i * 2); continue
            raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}")
        except urllib.error.URLError:
            if i < tries - 1:
                time.sleep(2 ** i * 2); continue
            raise


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="explore")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    ids = [r["openalex_id"] for r in csv.DictReader(open(ROOT / "data/derived/sample.csv"))
           if a.split == "all" or r["split"] == a.split]
    if a.limit:
        ids = ids[: a.limit]
    works = {}
    for line in open(ROOT / "data/raw/works.jsonl"):
        w = json.loads(line); works[w["openalex_id"]] = w
    done = set()
    if OUT.exists():
        for line in open(OUT):
            r = json.loads(line)
            if r["instr_hash"] == IH and r["text"]:
                done.add(r["openalex_id"])
    todo = [i for i in ids if i not in done]
    print(f"{len(ids)} 本中、言い換えが要るのは {len(todo)} 本", flush=True)
    f = open(OUT, "a")
    tin = tout = err = 0
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(call, normalize(works[i]["abstract"])): i for i in todo}
        for n, fu in enumerate(as_completed(futs), 1):
            i = futs[fu]
            try:
                txt, u = fu.result()
            except Exception as e:  # noqa: BLE001
                err += 1; print("  失敗", i, str(e)[:120], file=sys.stderr); continue
            tin += u.get("input_tokens", 0); tout += u.get("output_tokens", 0)
            with lock:
                f.write(json.dumps({"openalex_id": i, "model": MODEL, "instr_hash": IH, "text": txt}, ensure_ascii=False) + "\n"); f.flush()
            if n % 200 == 0:
                print(f"  {n}/{len(todo)} 本", flush=True)
    f.close()
    print(f"完了。入力 {tin:,}、出力 {tout:,} トークン。失敗 {err} 本。", flush=True)


if __name__ == "__main__":
    main()
