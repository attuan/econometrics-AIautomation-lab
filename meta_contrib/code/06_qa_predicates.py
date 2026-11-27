"""判定の点検（雑誌の格は使わない）。

1. 質問ごとの「はい」（P≥0.5）の割合、P の平均、両端（≤0.02 か ≥0.98）の割合。
2. 論理の整合: 種類の3問（P1・P2・P3）がどれも「はい」でない／2つ以上「はい」の割合。手法論文でない論文の S 質問。
3. プログラムで数えられる質問との照合: 要旨の語数（ST20 <100語・ST21 >250語）、決まり文句の書き出し（ST02）、
   宣伝語（ST17）、主語 we（ST07）。
4. 「A であって B ではない」型の質問は、A に当たる語が無い論文での「はい」の割合を見る（Bb の欠陥の再発を探す）。
- 入力: data/derived/predicates.csv、data/raw/works.jsonl、data/derived/sample.csv、questions/questions.toml
- 出力: research/qa_predicates.md（集計だけ。要旨の本文は出さない。正解づけ用の80本の個別の値は出さない）
"""
import csv, json, re, sys, tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    split = sys.argv[1] if len(sys.argv) > 1 else "explore"
    cfg = tomllib.load(open(ROOT / "questions/questions.toml", "rb"))
    qs = cfg["q"]
    smp = {r["openalex_id"]: r for r in csv.DictReader(open(ROOT / "data/derived/sample.csv"))}
    ids = {i for i, r in smp.items() if split == "all" or r["split"] == split}
    works = {}
    for line in open(ROOT / "data/raw/works.jsonl"):
        w = json.loads(line)
        if w["openalex_id"] in ids:
            works[w["openalex_id"]] = w
    P = defaultdict(dict)
    for r in csv.DictReader(open(ROOT / "data/derived/predicates.csv")):
        if r["openalex_id"] in ids and r["p"] not in ("", "None"):
            P[r["openalex_id"]][r["qid"]] = float(r["p"])
    ids = [i for i in ids if i in P and i in works]
    n = len(ids)
    L = []
    L.append(f"# 判定の点検（{split}、{n} 本）\n")
    L.append("> 自動生成（`code/06_qa_predicates.py`）。雑誌の格は使っていない。要旨の本文と、正解づけ用の論文の個別の値は載せない。\n")

    # 1. 分布
    L.append("## 1. 質問ごとの分布\n")
    L.append("| 質問 | 組 | はい（P≥0.5） | P の平均 | 両端の割合 | 欠け |")
    L.append("|---|---|---|---|---|---|")
    for q in qs:
        v = [P[i][q["id"]] for i in ids if q["id"] in P[i]]
        if not v:
            continue
        yes = sum(x >= 0.5 for x in v) / len(v)
        ext = sum(x <= 0.02 or x >= 0.98 for x in v) / len(v)
        L.append(f"| {q['id']} | {q['set']} | {yes:.0%} | {sum(v) / len(v):.2f} | {ext:.0%} | {n - len(v)} |")

    # 2. 整合
    L.append("\n## 2. 論理の整合\n")
    t = [[P[i].get(k, 0) >= 0.5 for k in ("P1", "P2", "P3")] for i in ids]
    none = sum(not any(x) for x in t) / n
    multi = sum(sum(x) >= 2 for x in t) / n
    L.append(f"- 種類の3問がどれも「はい」でない: {none:.1%}（その他の論文。サーベイなど）")
    L.append(f"- 種類の3問のうち2つ以上が「はい」: {multi:.1%}（矛盾。多ければ質問文を直す）")
    nm = [i for i in ids if P[i].get("P1", 0) < 0.5]
    for s in ("Sa", "Sb", "Sc"):
        v = [P[i][s] for i in nm if s in P[i]]
        if v:
            L.append(f"- 手法論文でない論文（{len(v)} 本）で {s} が「はい」: {sum(x >= 0.5 for x in v) / len(v):.0%}（H11 は手法論文に限るので分析には効かない）")

    # 3. 数えられる質問との照合
    L.append("\n## 3. プログラムで数えられる質問との照合\n")
    L.append("| 質問 | 数え方 | 一致率 | 数えて はい | モデルが はい |")
    L.append("|---|---|---|---|---|")
    FORMULAIC = re.compile(r"^\s*(this|the present|in this) (paper|study|article)\s+(investigates|examines|explores|analy[sz]es|studies|aims|seeks)", re.I)
    PROMO = re.compile(r"\b(novel|first|comprehensive|robust)\b", re.I)
    WE = re.compile(r"\bwe\b", re.I)
    checks = [
        ("ST20", "要旨が100語未満", lambda w: len(w["abstract"].split()) < 100),
        ("ST21", "要旨が250語超", lambda w: len(w["abstract"].split()) > 250),
        ("ST02", "書き出しが「This paper investigates…」型（正規表現）", lambda w: bool(FORMULAIC.search(w["abstract"]))),
        ("ST17", "novel / first / comprehensive / robust を含む", lambda w: bool(PROMO.search(w["abstract"]))),
        ("ST07", "we を3回以上使う（能動態の目安）", lambda w: len(WE.findall(w["abstract"])) >= 3),
    ]
    for qid, how, f in checks:
        pairs = [(f(works[i]), P[i][qid] >= 0.5) for i in ids if qid in P[i]]
        if not pairs:
            continue
        agree = sum(a == b for a, b in pairs) / len(pairs)
        L.append(f"| {qid} | {how} | {agree:.0%} | {sum(a for a, _ in pairs)} | {sum(b for _, b in pairs)} |")
    L.append("\nST02・ST07・ST17 の数え方は目安で、正解ではない。一致率が低い質問は、質問文か数え方のどちらかを見直す。")

    # 4. 前提つきの質問
    L.append("\n## 4. 前提つきの質問（前提に当たる語が無い論文での「はい」）\n")
    L.append("| 質問 | 前提の語 | 語が無い論文 | そのうち はい |")
    L.append("|---|---|---|---|")
    ML = re.compile(r"machine learning|artificial intelligence|\bAI\b|neural|deep learning|random forest|lasso|boosting", re.I)
    TREND = re.compile(r"cryptocurrenc|bitcoin|blockchain|covid|pandemic|\besg\b|climate|green|big data|machine learning|artificial intelligence|\bAI\b", re.I)
    COUNTRY = re.compile(r"\b(united states|u\.s\.|us|china|chinese|japan|india|germany|uk|united kingdom|europe|european|african?|asia[n]?|latin america|brazil|oecd|countr(y|ies)|province|state[s]?|cit(y|ies)|region(al)?|industry|sector|tourism|agricultur|bank(ing)?|energy|oil)\b", re.I)
    for qid, lab, rx in (("Bb", "機械学習・AI", ML), ("Bc", "流行の題材", TREND), ("Ba", "流行の題材", TREND),
                         ("Ga", "国・地域・業種の語", COUNTRY), ("Gd", "国・地域の語", COUNTRY)):
        no = [i for i in ids if qid in P[i] and not rx.search(works[i]["title"] + " " + works[i]["abstract"])]
        if no:
            y = sum(P[i][qid] >= 0.5 for i in no)
            L.append(f"| {qid} | {lab} | {len(no)} | {y}（{y / len(no):.0%}） |")
    L.append("\n語の一覧は粗い目安。語が無いのに「はい」が多い質問は、Bb と同じ欠陥を疑う。")
    out = ROOT / "research/qa_predicates.md"
    out.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
