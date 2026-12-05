"""型ごとの「はい」の線を、正解づけ80本で κ が最大になるように決める（ロック前の決定 (5)、2026-11-27 人が承認）。

- 入力: data/derived/label_sheet_attuan_20261127.csv（人の正解）、data/derived/predicates.csv
- 出力: research/type_thresholds.csv（型・線・κ・n・はいの数）。ロックで固定し、確証用の標本ではこの線を使う
- 線の候補は 0.05 から 0.95 まで 0.05 刻み。κ が同じなら 0.5 に近い線を選ぶ
- S1〜S3 は人が「手法の論文（T=M）」とした本だけで決める
- 格（結果変数）は使わない。80本はすべて探索用の標本
"""
import csv
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("le", ROOT / "code/05_label_eval.py")
le = importlib.util.module_from_spec(spec); spec.loader.exec_module(le)

LABELS = ROOT / "data/derived/label_sheet_attuan_20261127.csv"
OUT = ROOT / "research/type_thresholds.csv"
GRID = [round(0.05 * k, 2) for k in range(1, 20)]


def main():
    lab = le.read_labels(LABELS)
    m = le.model_scores()
    rows = []
    for t in [*le.TYPE_SETS, *le.S_ITEMS]:
        use = [i for i in lab if (t not in le.S_ITEMS or lab[i].get("T") == "M")]
        pairs = [(int(lab[i][t]), m[i][t]) for i in use if lab[i].get(t) in ("0", "1") and t in m.get(i, {})]
        y = [a for a, _ in pairs]; s = [b for _, b in pairs]
        best = max(GRID, key=lambda c: (le.kappa(y, [int(v >= c) for v in s], [0, 1]) or -1, -abs(c - 0.5)))
        k05 = le.kappa(y, [int(v >= 0.5) for v in s], [0, 1])
        kb = le.kappa(y, [int(v >= best) for v in s], [0, 1])
        item = le.S_ITEMS.get(t, "")
        rows.append(dict(type=t, item=item, threshold=best, kappa=round(kb, 3), kappa_at_05=round(k05, 3),
                         n=len(y), n_yes=sum(y)))
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == "__main__":
    main()
