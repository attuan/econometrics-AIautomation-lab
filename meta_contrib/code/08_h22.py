"""H22 の前半（格は使わない）: 要旨を言い換えても、内容の質問の判定が変わらないか。

- 入力: data/derived/predicates.csv（元の要旨）、data/derived/predicates_para.csv（言い換えた要旨。03_judge.py --text paraphrase）
- 内容の質問（P・C1・X・C2・G・S・B）ごとに、言い換え前後の P の相関（ピアソン）と、「はい」の一致率を出す。
  文体の質問（ST・TS）も同じく出す（言い換えが効いているかの確認。こちらは変わってよい）。
- 成功基準（H22 前半）: 内容の質問の相関の中央値が 0.8 以上。棄却: 0.6 未満。
- 出力: research/h22_part1_<split>.md（集計だけ）
- 使い方: python3 code/08_h22.py explore
"""
import csv, statistics, sys, tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(f, ids):
    P = {}
    for r in csv.DictReader(open(f)):
        if r["openalex_id"] in ids and r["p"] not in ("", "None"):
            P.setdefault(r["openalex_id"], {})[r["qid"]] = float(r["p"])
    return P


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sa = sum((x - ma) ** 2 for x in a) ** 0.5; sb = sum((y - mb) ** 2 for y in b) ** 0.5
    return None if sa == 0 or sb == 0 else sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def main():
    split = sys.argv[1] if len(sys.argv) > 1 else "explore"
    ids = {r["openalex_id"] for r in csv.DictReader(open(ROOT / "data/derived/sample.csv")) if split == "all" or r["split"] == split}
    A = load(ROOT / "data/derived/predicates.csv", ids)
    B = load(ROOT / "data/derived/predicates_para.csv", ids)
    common = [i for i in ids if i in A and i in B]
    qs = tomllib.load(open(ROOT / "questions/questions.toml", "rb"))["q"]
    rows = []
    for q in qs:
        pairs = [(A[i][q["id"]], B[i][q["id"]]) for i in common if q["id"] in A[i] and q["id"] in B[i]]
        if len(pairs) < 10:
            continue
        a, b = zip(*pairs)
        r = pearson(a, b)
        agree = sum((x >= 0.5) == (y >= 0.5) for x, y in pairs) / len(pairs)
        kind = "文体" if q["set"] in ("style", "H25") else "内容"
        rows.append((kind, q["id"], q["set"], len(pairs), r, agree, statistics.fmean(a), statistics.fmean(b)))
    content = [r[4] for r in rows if r[0] == "内容" and r[4] is not None]
    style = [r[4] for r in rows if r[0] == "文体" and r[4] is not None]
    med = statistics.median(content) if content else float("nan")
    verdict = "支持" if med >= 0.8 else ("棄却" if med < 0.6 else "保留")
    L = [f"# H22 前半: 言い換えても判定は変わらないか（{split}、{len(common)} 本）", "",
         "> 自動生成（`code/08_h22.py`）。格は使っていない。言い換えは gpt-5.5-2026-04-23、判定は gpt-6-luna。", "",
         f"- 内容の質問の相関の中央値: **{med:.2f}**（成功基準 0.8 以上、棄却 0.6 未満）→ {verdict}（{'探索' if split == 'explore' else '確証'}）",
         f"- 文体の質問の相関の中央値: {statistics.median(style):.2f}（言い換えが効いていれば、内容より低くなるはず）" if style else "", "",
         "| 種類 | 質問 | 組 | n | 相関 | はい の一致率 | 平均P（元） | 平均P（言い換え） |", "|---|---|---|---|---|---|---|---|"]
    for k, qid, st, n, r, ag, ma, mb in sorted(rows, key=lambda x: (x[0] != "内容", x[4] if x[4] is not None else 9)):
        L.append(f"| {k} | {qid} | {st} | {n} | {'' if r is None else f'{r:.2f}'} | {ag:.0%} | {ma:.2f} | {mb:.2f} |")
    out = ROOT / f"research/h22_part1_{split}.md"
    out.write_text("\n".join(L) + "\n"); print("\n".join(L[:8]))


if __name__ == "__main__":
    main()
