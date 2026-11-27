"""標本から、分析の段階で外す論文の一覧を作る（sample.csv は作り直さない。作り直すと乱数の並びがずれて標本が入れ替わるため）。

- 対象: 研究論文でない記事のうち、02_split.py の題目の条件で漏れたもの。
  討論（Discussion of …）・コメント（Comment on …）・回答（Rejoinder / Reply / Response）。
  2026-11-24、正解づけで人が見つけた（「Discussion of …」が研究論文でなかった）。
- 既定ではすべて外す。コメントは査読を経た短い論文（誤りの指摘）のこともあるので、外さない版を感度分析に置く。
- 出力: research/exclusions.csv（openalex_id, split, kind, title）。題目は公開の書誌なので載せる。
- 使い方: python3 code/02b_exclusions.py
"""
import csv, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RULES = [
    ("discussion", re.compile(r"\bdiscussion of\b|^a discussion\b|^discussion\b|\bdiscussion:", re.I)),
    ("rejoinder", re.compile(r"\brejoinder\b|^reply\b|\breply to\b|^response to\b|\ba reply\b", re.I)),
    ("comment", re.compile(r"\bcomments? on\b|^a comment\b|^comment\b|:\s*a comment\b", re.I)),
]


def main():
    smp = {r["openalex_id"]: r for r in csv.DictReader(open(ROOT / "data/derived/sample.csv"))}
    rows = []
    for line in open(ROOT / "data/raw/works.jsonl"):
        w = json.loads(line)
        if w["openalex_id"] not in smp:
            continue
        for kind, rx in RULES:
            if rx.search(w["title"]):
                rows.append({"openalex_id": w["openalex_id"], "split": smp[w["openalex_id"]]["split"], "kind": kind, "title": w["title"]})
                break
    out = ROOT / "research/exclusions.csv"
    with open(out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["openalex_id", "split", "kind", "title"]); wr.writeheader(); wr.writerows(rows)
    from collections import Counter
    print(f"{out}: {len(rows)} 本", dict(Counter(r["kind"] for r in rows)), dict(Counter(r["split"] for r in rows)))


if __name__ == "__main__":
    main()
