#!/usr/bin/env python3
"""段階1: 決定モデルで測り直した軸の点（themes_dm.csv）を、いまの採点（一次採点・ブラインド再採点・補正後）と比べる。

    python3 tools/compare_theme_scores.py     # theme/research/dm/report.md と dm/items.csv を書く

見ること:
  1. 質問の点検: P の分布、同じ軸の他の質問との相関（向きをそろえた後）。負の相関の質問は、軸と別のものを測っている
  2. 軸ごとの一致: 決定モデルの点と、2人の AI 採点者の点の順位相関。基準は「2人の AI 採点者どうしの相関」
  3. 合計点の安定さ: 質問を半分ずつに分けたときの一致（折半法）、合計点どうしの相関、上位20個の重なり
  4. 人の判断との一致: 人が選んだ10個（DECISIONS.md D13）を、各採点の合計点がどれだけ上に並べるか（AUC）
  5. 偏り: トラックごとの合計点、甘辛（軸の平均）
すべて探索の集計である。人が選んだ10個は、補正後の点の星取り表を見て選ばれたので、補正後の点に有利な比較になる。
"""
import csv
import math
import statistics
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_themes  # noqa: E402

R = ROOT / "theme/research"
HUMAN_TOP10 = ["T021", "T031", "T036", "T039", "T063", "T065", "T068", "T069", "T076", "T099"]  # DECISIONS.md D13（2026-11-14）
ORDER = "QNRTIWEDXLFCUOS"


def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = statistics.fmean(a), statistics.fmean(b)
    sa = math.sqrt(sum((x - ma) ** 2 for x in a))
    sb = math.sqrt(sum((y - mb) ** 2 for y in b))
    return float("nan") if sa == 0 or sb == 0 else sum((x - ma) * (y - mb) for x, y in zip(a, b)) / (sa * sb)


def spearman(a, b):
    return pearson(ranks(a), ranks(b))


def auc(score, pos):
    """pos（id の集合）を、score（id → 値）がどれだけ上に並べるか"""
    p = [v for k, v in score.items() if k in pos]
    n = [v for k, v in score.items() if k not in pos]
    return sum((x > y) + 0.5 * (x == y) for x in p for y in n) / (len(p) * len(n))


def total_from_axes(s, arows, groups):
    """軸の点（dict 軸 → 1〜5）から、4群の点と合計点（score_themes.py と同じ式。上限2点の規則は使わない）"""
    g = []
    for grp in groups:
        m = [r["axis"] for r in arows if r["group"] == grp]
        g.append(20 * sum(s[a] for a in m) / len(m))
    return g, math.exp(sum(math.log(x) for x in g) / len(g))


def alpha(items):
    """クロンバックの α。items = 質問ごとの値のリスト（向きをそろえた後）"""
    k = len(items)
    tot = [sum(x) for x in zip(*items)]
    vt = statistics.pvariance(tot)
    return float("nan") if vt == 0 else k / (k - 1) * (1 - sum(statistics.pvariance(i) for i in items) / vt)


def f(x, d=2):
    return "―" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.{d}f}"


def main():
    cfg = tomllib.load(open(R / "axis_questions.toml", "rb"))
    qs = cfg["q"]
    arows = score_themes.read_csv(R / "axes.csv")
    axes = [r["axis"] for r in arows]
    groups = list(dict.fromkeys(r["group"] for r in arows))
    themes = {t["id"]: t for t in score_themes.read_csv(R / "themes.csv")}
    P = {}
    for r in score_themes.read_csv(R / "dm/predicates.csv"):
        if r["p"] not in ("", "None"):
            P.setdefault(r["id"], {})[r["qid"]] = float(r["p"])
    # 答えの無い質問（決定モデルが答えを返さなかったもの）は、その軸の残りの質問の平均で埋める
    ids = [i for i in themes if all(any(q["id"] in P.get(i, {}) for q in qs if q["axis"] == ax) for ax in axes)]
    n_missing = sum(q["id"] not in P[i] for i in ids for q in qs)
    A = {}
    for i in ids:
        raw = {q["id"]: (1 - P[i][q["id"]]) if q["rev"] else P[i][q["id"]] for q in qs if q["id"] in P[i]}
        A[i] = {q["id"]: raw.get(q["id"], statistics.fmean([raw[o["id"]] for o in qs if o["axis"] == q["axis"] and o["id"] in raw] or [0.5])) for q in qs}
        for q in qs:
            P[i].setdefault(q["id"], 1 - A[i][q["id"]] if q["rev"] else A[i][q["id"]])
    dm = {i: {ax: 1 + 4 * statistics.fmean(A[i][q["id"]] for q in qs if q["axis"] == ax) for ax in axes} for i in ids}
    rec = {i: {ax: float(themes[i][ax]) for ax in axes} for i in ids}                       # 補正後（いまの星取り表）
    prim = {r["id"]: dict(zip(ORDER, map(float, r["scores"])))
            for r in csv.DictReader(open(R / "incoming/econometrics_themes.tsv", encoding="utf-8"), delimiter="\t")}
    blind = {r["id"]: {ax: float(r[ax]) for ax in axes} for r in score_themes.read_csv(R / "calibration/blind.csv")}
    both = [i for i in ids if i in prim and i in blind]                                      # 2人の AI 採点がある100テーマ

    L = ["# 決定モデルで測り直した採点軸と、いまの採点の比較", "",
         "> 自動生成（`tools/compare_theme_scores.py`）。手で直さない。読み方と判断は `decision_scoring.md`。",
         f"> 判定: OpenAI Decisions API（gpt-6-luna）、{len(ids)} テーマ × {len(qs)} 問（1軸4問＋参考2問）。**すべて探索の集計である。**",
         f"> いまの採点との比較は、2人の AI 採点（一次採点とブラインド再採点）がそろう {len(both)} テーマで行う。",
         f"> 決定モデルが答えを返さなかった質問は {n_missing} 個で、同じ軸の残りの質問の平均で埋めた。", ""]

    # ---- 1. 質問の点検
    items = []
    for q in qs:
        v = [P[i][q["id"]] for i in ids]
        ext = sum(x < 0.05 or x > 0.95 for x in v) / len(v)
        if q.get("ref"):
            ir, cx = float("nan"), float("nan")
        else:
            rest = [statistics.fmean(A[i][o["id"]] for o in qs if o["axis"] == q["axis"] and o["id"] != q["id"]) for i in ids]
            ir = spearman([A[i][q["id"]] for i in ids], rest)
            cx = spearman([A[i][q["id"]] for i in both], [(prim[i][q["axis"]] + blind[i][q["axis"]]) / 2 for i in both])
        items.append(dict(qid=q["id"], axis=q["axis"], rev=int(q["rev"]), mean_p=statistics.fmean(v), sd_p=statistics.pstdev(v),
                          extreme=ext, item_rest=ir, cor_ai=cx, note=q["note"]))
    with open(R / "dm/items.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(items[0]))
        w.writeheader()
        w.writerows({k: (round(v, 3) if isinstance(v, float) else v) for k, v in it.items()} for it in items)
    bad = [it for it in items if not math.isnan(it["item_rest"]) and (it["item_rest"] < 0.1 or it["sd_p"] < 0.05)]
    L += ["## 1. 質問の点検", "",
          f"質問ごとの値は `dm/items.csv`。下は、同じ軸の他の質問と合わない質問（向きをそろえた後の順位相関が0.1未満）か、ほとんど動かない質問（P の標準偏差が0.05未満）。{len(bad)} 問。", "",
          "| 質問 | 中身 | P の平均 | P の標準偏差 | 軸の他の質問との相関 | AI 採点（2人の平均）との相関 |", "|---|---|---|---|---|---|"]
    L += [f"| {it['qid']} | {it['note']} | {f(it['mean_p'])} | {f(it['sd_p'])} | {f(it['item_rest'])} | {f(it['cor_ai'])} |" for it in bad]

    # ---- 2. 軸ごとの一致
    L += ["", "## 2. 軸ごとの一致（順位相関）", "",
          "基準は「一次採点とブラインド再採点の相関」（2人の AI 採点者がどれだけ合うか）。α は、同じ軸の4問がどれだけそろって動くか。", "",
          "| 軸 | 名前 | 一次×ブラインド | 決定モデル×一次 | 決定モデル×ブラインド | 決定モデル×2人の平均 | α（4問） | いまの点の種類数 | 平均（補正後→決定モデル） |",
          "|---|---|---|---|---|---|---|---|---|"]
    name = {r["axis"]: r["name"] for r in arows}
    ax_stats = {}
    for ax in axes:
        a = [prim[i][ax] for i in both]
        b = [blind[i][ax] for i in both]
        d = [dm[i][ax] for i in both]
        al = alpha([[A[i][q["id"]] for i in ids] for q in qs if q["axis"] == ax])
        ax_stats[ax] = (spearman(a, b), spearman(d, a), spearman(d, b), spearman(d, [(x + y) / 2 for x, y in zip(a, b)]), al)
        L.append(f"| {ax} | {name[ax]} | {f(ax_stats[ax][0])} | {f(ax_stats[ax][1])} | {f(ax_stats[ax][2])} | {f(ax_stats[ax][3])} | {f(al)} | "
                 f"{len({rec[i][ax] for i in both})} | {f(statistics.fmean(rec[i][ax] for i in both))}→{f(statistics.fmean(dm[i][ax] for i in both))} |")
    med = lambda k: statistics.median(v[k] for v in ax_stats.values())  # noqa: E731
    L += [f"| 中央値 | | {f(med(0))} | {f(med(1))} | {f(med(2))} | {f(med(3))} | {f(med(4))} | | |"]

    # ---- 3. 合計点
    tot = {"一次採点": {i: total_from_axes(prim[i], arows, groups)[1] for i in both},
           "ブラインド再採点": {i: total_from_axes(blind[i], arows, groups)[1] for i in both},
           "補正後（いまの星取り表）": {i: total_from_axes(rec[i], arows, groups)[1] for i in both},
           "決定モデル": {i: total_from_axes(dm[i], arows, groups)[1] for i in both}}
    tot["決定モデルの総合判定1問（HO）"] = {i: P[i]["HO"] for i in both}
    # 軸ごとに集団の中の順位（百分位）に直してから合計する版: 質問ごとの甘辛を消す
    pct = {}
    for ax in axes:
        r = ranks([dm[i][ax] for i in both])
        for i, x in zip(both, r):
            pct.setdefault(i, {})[ax] = 1 + 4 * (x - 0.5) / len(both)
    tot["決定モデル（軸を順位に直す）"] = {i: total_from_axes(pct[i], arows, groups)[1] for i in both}
    keys = list(tot)
    L += ["", "## 3. 合計点どうしの相関と、上位20個の重なり", "", "| | " + " | ".join(keys) + " |", "|---|" + "---|" * len(keys)]
    top = {k: set(sorted(both, key=lambda i: -tot[k][i])[:20]) for k in keys}
    for k in keys:
        L.append(f"| {k} | " + " | ".join(f"{f(spearman([tot[k][i] for i in both], [tot[m][i] for i in both]))}（{len(top[k] & top[m])}）" for m in keys) + " |")
    L += ["", "値は順位相関、かっこ内は上位20個のうち両方に入った数。"]
    # 折半法: 各軸の4問を2問ずつに分け、別々に合計点を作る
    half = [{}, {}]
    for h in (0, 1):
        for i in ids:
            s = {ax: 1 + 4 * statistics.fmean(A[i][q["id"]] for q in [x for x in qs if x["axis"] == ax][h::2]) for ax in axes}
            half[h][i] = total_from_axes(s, arows, groups)[1]
    rh = spearman([half[0][i] for i in ids], [half[1][i] for i in ids])
    L += ["", f"**折半法**: 各軸の4問を2問ずつに分けて合計点を2つ作ると、順位相関は {f(rh)}（{len(ids)} テーマ）。"
          f"4問に戻したときの信頼性（スピアマン・ブラウンの式）は {f(2 * rh / (1 + rh))}。",
          f"比べる基準: 2人の AI 採点者の合計点の順位相関は {f(spearman([tot['一次採点'][i] for i in both], [tot['ブラインド再採点'][i] for i in both]))}。"]

    # ---- 4. 人の判断との一致
    pos = set(HUMAN_TOP10) & set(both)
    L += ["", "## 4. 人が選んだ10個（D13）を、どれだけ上に並べるか", "",
          "AUC = 人が選んだテーマが、選ばなかったテーマより上に来る確率。0.5 は無作為。人は補正後の点の星取り表を見て選んだので、補正後の点に有利である。", "",
          "| 採点 | AUC（合計点） | 選んだ10個のうち上位20に入った数 | " + " | ".join(groups) + " |", "|---|---|---|" + "---|" * len(groups)]
    src = {"一次採点": prim, "ブラインド再採点": blind, "補正後（いまの星取り表）": rec, "決定モデル": dm, "決定モデル（軸を順位に直す）": pct}
    for k, s in src.items():
        ga = [auc({i: total_from_axes(s[i], arows, groups)[0][g] for i in both}, pos) for g in range(len(groups))]
        L.append(f"| {k} | {f(auc(tot[k], pos))} | {len(pos & top[k])} | " + " | ".join(f(x) for x in ga) + " |")
    L.append(f"| 決定モデルの総合判定1問（HO） | {f(auc(tot['決定モデルの総合判定1問（HO）'], pos))} | {len(pos & top['決定モデルの総合判定1問（HO）'])} | " + " | ".join("―" for _ in groups) + " |")
    L += ["", "軸ごとの AUC（人が選んだ10個）:", "", "| 軸 | " + " | ".join(axes) + " |", "|---|" + "---|" * len(axes)]
    for k in ("補正後（いまの星取り表）", "決定モデル"):
        L.append(f"| {k} | " + " | ".join(f(auc({i: src[k][i][ax] for i in both}, pos)) for ax in axes) + " |")

    # ---- 5. 偏り
    L += ["", "## 5. トラックごとの合計点の平均", "", "| 採点 | " + " | ".join(("method", "structural", "causal")) + " | 上位20個のトラック |", "|---|---|---|---|---|"]
    for k in ("補正後（いまの星取り表）", "決定モデル", "決定モデル（軸を順位に直す）"):
        m = [statistics.fmean(tot[k][i] for i in both if themes[i]["track"] == t) for t in ("method", "structural", "causal")]
        c = {t: sum(themes[i]["track"] == t for i in top[k]) for t in ("method", "structural", "causal")}
        L.append(f"| {k} | " + " | ".join(f(x, 1) for x in m) + f" | method {c['method']}・structural {c['structural']}・causal {c['causal']} |")
    L += ["", f"標本の内訳: " + "、".join(f"{t} {sum(themes[i]['track'] == t for i in both)}" for t in ("method", "structural", "causal")) + "。"]

    # ---- 6. 食い違いの一覧（人が見る所を絞る）
    # 軸ごとに、集団の中の順位（百分位）が補正後の点と50以上ずれたテーマを挙げ、いちばん効いた質問を添える
    flags = []
    for ax in axes:
        pr = dict(zip(ids, ranks([rec[i][ax] for i in ids])))
        pd = dict(zip(ids, ranks([dm[i][ax] for i in ids])))
        for i in ids:
            gap = 100 * (pd[i] - pr[i]) / len(ids)
            if abs(gap) >= 50:
                aq = [q for q in qs if q["axis"] == ax]
                # 食い違いの向きに最も効いた質問（決定モデルが高いなら、向きをそろえた P が最大の質問）
                q = max(aq, key=lambda x: A[i][x["id"]] * (1 if gap > 0 else -1))
                flags.append(dict(id=i, axis=ax, score_now=rec[i][ax], score_dm=round(dm[i][ax], 2), pct_now=round(100 * pr[i] / len(ids)),
                                  pct_dm=round(100 * pd[i] / len(ids)), qid=q["id"], p=round(P[i][q["id"]], 2), question=q["note"].split("。v2")[0],
                                  theme=themes[i]["theme"]))
    flags.sort(key=lambda r: -abs(r["pct_dm"] - r["pct_now"]))
    with open(R / "dm/flags.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(flags[0]))
        w.writeheader()
        w.writerows(flags)
    by_ax = {ax: sum(r["axis"] == ax for r in flags) for ax in axes}
    L += ["", "## 6. 食い違いの一覧（人が見る所）", "",
          f"軸ごとの順位（百分位）が、いまの点と決定モデルで50以上ずれた組は {len(flags)} 個（{len(ids)} テーマ × {len(axes)} 軸 = {len(ids) * len(axes)} 個のうち）。全件は `dm/flags.csv`。",
          "軸ごとの数: " + "、".join(f"{ax} {n}" for ax, n in by_ax.items()) + "。", "",
          "| テーマ | 軸 | いまの点 | 決定モデル | 最も効いた質問 | P(はい) |", "|---|---|---|---|---|---|"]
    L += [f"| {r['id']} {r['theme'][:28]} | {r['axis']} | {r['score_now']:.0f} | {r['score_dm']} | {r['question']} | {r['p']} |" for r in flags[:12]]

    (R / "dm/report.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
