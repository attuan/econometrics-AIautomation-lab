"""分析用の表を作る: 論文1行に、雑誌・格・年・要旨の出所・語数と、全質問の P(はい) を横に並べる。

- 入力: data/derived/sample.csv、data/derived/predicates.csv、data/raw/works.jsonl、research/journal_tiers.csv
- 出力: data/derived/analysis_<split>.csv
- **格（結果変数）を付けるので、ロック前は --split explore だけ**に使う。confirm はロックの後に作る。
- 使い方: python3 code/09_build_analysis.py explore
"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from lib.textnorm import normalize  # noqa: E402


def main():
    split = sys.argv[1] if len(sys.argv) > 1 else "explore"
    if split != "explore":
        lock = ROOT / "prereg/LOCK.json"
        if not (lock.exists() and "locked_at" in lock.read_text()):
            sys.exit("未ロック: 確証用の標本に格を付けるのはロックの後（AGENTS.md §4.1）。")
    tiers = {r["name"]: r for r in csv.DictReader(open(ROOT / "research/journal_tiers.csv"))}
    smp = {r["openalex_id"]: r for r in csv.DictReader(open(ROOT / "data/derived/sample.csv")) if r["split"] == split}
    works = {}
    for line in open(ROOT / "data/raw/works.jsonl"):
        w = json.loads(line)
        if w["openalex_id"] in smp:
            works[w["openalex_id"]] = w
    P, qids = {}, []
    for r in csv.DictReader(open(ROOT / "data/derived/predicates.csv")):
        if r["openalex_id"] in smp:
            P.setdefault(r["openalex_id"], {})[r["qid"]] = r["p"] if r["p"] not in ("None",) else ""
            if r["qid"] not in qids:
                qids.append(r["qid"])
    # 研究論文でない記事（討論・コメント・回答。research/exclusions.csv）は、kind 列で分かるようにして残す。
    # 分析のスクリプト（10_confirm.R）が既定で外し、コメントを残す版を感度分析に置く。
    excl = {r["openalex_id"]: r["kind"] for r in csv.DictReader(open(ROOT / "research/exclusions.csv"))}
    out = ROOT / f"data/derived/analysis_{split}.csv"
    with open(out, "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["openalex_id", "journal", "tier", "tier_draft", "year", "source", "words", "label_set", "excluded_kind"] + qids)
        n = 0
        for i, s in smp.items():
            w = works[i]; t = tiers[s["journal"]]
            wr.writerow([i, s["journal"], t["tier"], t["tier_draft"], w["year"], w.get("abstract_source") or "",
                         len(normalize(w["abstract"]).split()), s["label_set"], excl.get(i, "")] + [P.get(i, {}).get(q, "") for q in qids])
            n += 1
    print(f"{out}（{n} 本）")


if __name__ == "__main__":
    main()
