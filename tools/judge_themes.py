#!/usr/bin/env python3
"""段階1: テーマの票に、採点軸の質問（theme/research/axis_questions.toml）を決定モデルで当てる。

    python3 tools/judge_themes.py [--limit N] [--ids T001,T002] [--workers 8] [--retest N]

- 決定モデル（OpenAI Decisions API、predicate 型）に渡すのは、テーマの票の事実の欄だけ（FIELDS）。
  **元の点・点の根拠（rationale）・勝てる理由（win_thesis）は渡さない。** 渡すと、前の採点をなぞるだけになる。
- 1テーマ1リクエスト（全質問をまとめて送る）。答えは P(はい)。
- キャッシュ: theme/research/dm/judge_cache.jsonl（テーマ id × 質問文のハッシュ × 渡した文のハッシュ）。
  質問文か票を直すと、その分だけ取り直す。
- 出力: theme/research/dm/predicates.csv（id, qid, p）、theme/research/themes_dm.csv（軸の点を P から作った採点表）。
  score_themes.py は、axes.csv の source が dm の軸（D・X・L・S。DECISIONS.md D16）だけ、ここから点を取る。
  **票（themes.csv）を直したら、このスクリプトを走らせ直す。** 走らせ直すまで、直したテーマは AI 採点の点に戻る
- --retest N: 先頭 N テーマをキャッシュを使わずにもう一度判定し、1回目との差を dm/retest.csv に書く（再現性の点検）
- キーはリポジトリ直下の .env から読む（値は表示しない）。テーマの票は自分たちの文章で、区分は T0。
"""
import argparse
import csv
import hashlib
import json
import os
import sys
import time
import tomllib
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = "gpt-6-luna"
URL = "https://api.openai.com/v1/decisions"
QFILE = ROOT / "theme/research/axis_questions.toml"
THEMES = ROOT / "theme/research/themes.csv"
DM = ROOT / "theme/research/dm"
CACHE = DM / "judge_cache.jsonl"
# 票のうち、決定モデルに渡す欄（事実の欄だけ）。見出しは票の中での呼び名
FIELDS = [("track", "Track"), ("design", "設計"), ("theme", "テーマ"), ("first_project", "最初の6か月でやること"),
          ("nearest", "いちばん近い既存研究と、それぞれとの差"), ("competitors", "競合（論文・チーム・ライブラリ）"),
          ("lit_trend", "直近の研究動向"), ("data_sources", "使うデータと秘匿区分"), ("data_check", "データの確認"),
          ("risks", "主なリスク")]


def load_env(path=ROOT / ".env"):
    if not path.exists():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            k, v = k.strip(), v.strip().strip('"').strip("'")
            if k and v and k not in os.environ:
                os.environ[k] = v


def sha(text, n=16):
    return hashlib.sha256(text.encode()).hexdigest()[:n]


def sheet_body(t):
    return "\n".join(f"{label}: {(t.get(col) or '').strip() or '（記載なし）'}" for col, label in FIELDS)


def sheet_hash(t):
    """票（決定モデルに渡す欄）の指紋。score_themes.py が、票を直した後の古い判定を使わないために見る"""
    return sha(sheet_body(t), 12)


def build_input(pre, t):
    return f"{pre}\n\n{sheet_body(t)}"


def call(input_text, questions, tries=6):
    body = json.dumps({"model": MODEL, "input": input_text, "questions": questions}).encode()
    for i in range(tries):
        req = urllib.request.Request(URL, data=body, headers={
            "Authorization": "Bearer " + os.environ["OPENAI_API_KEY"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and i < tries - 1:
                time.sleep(2 ** i * 2)
                continue
            raise RuntimeError(f"HTTP {e.code}: {e.read()[:300]!r}")
        except urllib.error.URLError:
            if i < tries - 1:
                time.sleep(2 ** i * 2)
                continue
            raise


def judge(pre, t, qs):
    text = build_input(pre, t)
    r = call(text, [{"type": "predicate", "name": q["id"], "instructions": q["text"]} for q in qs])
    by = {x.get("name"): x for x in r["answers"]}
    rows = [{"id": t["id"], "qid": q["id"], "h": sha(MODEL + "\n" + q["text"]), "t": sha(text),
             "p": by.get(q["id"], {}).get("probability") if by.get(q["id"], {}).get("type") == "predicate" else None}
            for q in qs]
    return rows, r.get("usage", {}).get("input_tokens", 0)


def axis_scores(qs, p):
    """質問ごとの P（dict qid → p）から、軸の点（1〜5 の連続値）を作る。参考の質問は除く。答えの無い質問は平均から外す"""
    out = {}
    for ax in dict.fromkeys(q["axis"] for q in qs if not q.get("ref")):
        v = [(1 - p[q["id"]]) if q["rev"] else p[q["id"]] for q in qs if q["axis"] == ax and not q.get("ref") and p.get(q["id"]) is not None]
        out[ax] = 1 + 4 * sum(v) / len(v) if v else None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--ids", default="")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--retest", type=int, default=0)
    a = ap.parse_args()
    load_env()
    cfg = tomllib.load(open(QFILE, "rb"))
    pre, qs = cfg["preamble"], cfg["q"]
    themes = list(csv.DictReader(open(THEMES, encoding="utf-8")))
    todo_t = [t for t in themes if not a.ids or t["id"] in a.ids.split(",")]
    if a.limit:
        todo_t = todo_t[: a.limit]
    DM.mkdir(exist_ok=True)
    cache = {}
    if CACHE.exists():
        for line in open(CACHE):
            c = json.loads(line)
            cache[(c["id"], c["h"], c["t"])] = c["p"]
    key = lambda t, q: (t["id"], sha(MODEL + "\n" + q["text"]), sha(build_input(pre, t)))  # noqa: E731

    if a.retest:
        rows = []
        with ThreadPoolExecutor(a.workers) as ex:
            for res, _ in ex.map(lambda t: judge(pre, t, qs), themes[: a.retest]):
                for r in res:
                    rows.append([r["id"], r["qid"], cache.get((r["id"], r["h"], r["t"])), r["p"]])
        with open(DM / "retest.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["id", "qid", "p_first", "p_second"])
            w.writerows(rows)
        d = [abs(x[2] - x[3]) for x in rows if x[2] is not None and x[3] is not None]
        print(f"再判定 {a.retest} テーマ・{len(d)} 問。|差| の平均 {sum(d) / len(d):.4f}、最大 {max(d):.3f}")
        return

    jobs = [(t, [q for q in qs if key(t, q) not in cache]) for t in todo_t]
    jobs = [(t, q) for t, q in jobs if q]
    print(f"{len(todo_t)} テーマ中、取り直しが要るのは {len(jobs)} テーマ（{sum(len(q) for _, q in jobs)} 問）", flush=True)
    tokens = errors = 0
    with open(CACHE, "a") as out, ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(judge, pre, t, q): t["id"] for t, q in jobs}
        for f in as_completed(futs):
            try:
                rows, tk = f.result()
            except Exception as e:  # noqa: BLE001
                errors += 1
                print("  失敗", futs[f], str(e)[:200], file=sys.stderr)
                continue
            tokens += tk
            for r in rows:
                out.write(json.dumps(r) + "\n")
                cache[(r["id"], r["h"], r["t"])] = r["p"]
            out.flush()

    # 結果: いまの票・いまの質問文に対する値だけを書く
    axes = list(dict.fromkeys(q["axis"] for q in qs if not q.get("ref")))
    with open(DM / "predicates.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "qid", "p"])
        for t in themes:
            for q in qs:
                w.writerow([t["id"], q["id"], cache.get(key(t, q))])
    done = 0
    with open(ROOT / "theme/research/themes_dm.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[*themes[0], "sheet_hash"])
        w.writeheader()
        for t in themes:
            p = {q["id"]: cache.get(key(t, q)) for q in qs}
            s = axis_scores(qs, p)
            if any(s[ax] is None for ax in axes):
                continue  # 未判定のテーマは載せない
            row = dict(t)
            for ax in axes:
                row[ax] = f"{s[ax]:.2f}"
            row["K"] = f"{1 + 4 * p['K1']:.2f}" if p.get("K1") is not None else t["K"]
            row["status"] = "dm"
            row["sheet_hash"] = sheet_hash(t)
            w.writerow(row)
            done += 1
    print(f"完了。入力 {tokens:,} トークン。失敗 {errors} 件。{done} テーマを themes_dm.csv に書いた。", flush=True)


if __name__ == "__main__":
    main()
