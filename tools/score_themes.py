#!/usr/bin/env python3
"""段階1: テーマの採点表から、4群の点と合計点を出す。

    python3 tools/score_themes.py [--themes CSV] [--axes CSV] [--out CSV] [--top N]

- 軸に重みは付けない。重く見たい項目があれば、その群や軸の点を直接見る（星取り表で並べ替える）。
- 群の点 = 群に属する軸の平均 × 20（20〜100点）。群は「問いの価値・信頼性・実行可能性・競争と出口」。
- 合計点 = 4群の点の幾何平均。1つの群が弱いと全体が下がる。
- 根拠の無い点は上限2点にする: N は nearest 欄（いちばん近い既存研究3本との差）、D は data_check 欄
  （データ名と必要な変数の確認）が空なら、2点を上限として計算する。
- 軸の点の出所は axes.csv の source 列で決まる（DECISIONS.md D16、2026-12-01）。
  ai = themes.csv の点（AI の採点を人が補正したもの。1〜5 の整数）。
  dm = 決定モデルの判定（tools/judge_themes.py が作る themes_dm.csv。1〜5 の連続値）。
  dm の軸でも、判定が無いテーマ・票を直した後で判定し直していないテーマは、ai の点を使う（dm_stale に出る）。
- 決定モデルと AI 採点で、軸の順位が大きく食い違う所は flags に出る（tools/compare_theme_scores.py の dm/flags.csv）。
軸・選ぶときの条件の定義は theme/research/00_plan.md。
"""
import argparse
import csv
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = {"N": "nearest", "D": "data_check"}  # 軸 → 根拠を書く列。空なら上限 CAP 点
CAP = 2
# 選ぶときの条件（上位10個の組合せ）。portal/assets/themes.js も同じ値を使う
PORTFOLIO = {"max_same_design": 4, "min_per_track": 2, "size": 10}


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_dm(path):
    """決定モデルの点（themes_dm.csv）を id → 行 で返す。無ければ空"""
    return {r["id"]: r for r in read_csv(path)} if Path(path).exists() else {}


def load_flags(path):
    """食い違いの一覧（dm/flags.csv）を id → 軸のリスト で返す。無ければ空"""
    out = {}
    if Path(path).exists():
        for r in read_csv(path):
            out.setdefault(r["id"], []).append(r["axis"])
    return out


def load(themes_path=ROOT / "theme/research/themes.csv", axes_path=ROOT / "theme/research/axes.csv",
         dm_path=ROOT / "theme/research/themes_dm.csv", flags_path=ROOT / "theme/research/dm/flags.csv", use_dm=True):
    """採点して、(行のリスト, 軸のリスト, 軸の行, 群のリスト) を返す。portal/build.py からも使う。"""
    from judge_themes import sheet_hash  # 票の指紋（決定モデルに渡した欄が変わっていないかを見る）
    arows = read_csv(axes_path)
    axes = [r["axis"] for r in arows]
    groups = list(dict.fromkeys(r["group"] for r in arows))
    dm_axes = [r["axis"] for r in arows if r.get("source") == "dm"] if use_dm else []
    dm = load_dm(dm_path) if dm_axes else {}
    flags = load_flags(flags_path) if use_dm else {}
    out = []
    for t in read_csv(themes_path):
        try:
            s = {a: float(t[a]) for a in [*axes, "K"]}
        except (KeyError, ValueError) as e:
            sys.exit(f"{t.get('id', '?')}: 軸の点が読めません（{e}）")
        d = dm.get(t["id"])
        fresh = bool(d) and d.get("sheet_hash") == sheet_hash(t)
        used = []
        if fresh:
            for a in dm_axes:
                t = {**t, f"ai_{a}": t[a], a: d[a]}
                s[a] = float(d[a])
                used.append(a)
        bad = [a for a in s if not 1 <= s[a] <= 5]
        if bad:
            sys.exit(f"{t['id']}: 1–5 の範囲外の軸 {bad}")
        row = dict(t)
        capped = []
        for a, col in EVIDENCE.items():
            if not (t.get(col) or "").strip() and s[a] > CAP:
                row[f"raw_{a}"], s[a] = t[a], float(CAP)
                row[a] = str(CAP)
                capped.append(a)
        row["capped"] = " ".join(capped)
        row["dm_axes"] = " ".join(used)
        row["dm_stale"] = "1" if dm_axes and not fresh else ""
        row["flags"] = " ".join(a for a in flags.get(t["id"], []) if a not in used) if fresh else ""
        log_sum = 0.0
        for i, g in enumerate(groups, 1):
            members = [r["axis"] for r in arows if r["group"] == g]
            score = 20 * sum(s[a] for a in members) / len(members)
            row[f"g{i}"] = round(score, 1)
            log_sum += math.log(score)
        row["total"] = round(math.exp(log_sum / len(groups)), 1)
        out.append(row)
    out.sort(key=lambda r: -r["total"])
    for i, r in enumerate(out, 1):
        r["pos"] = i
    return out, axes, arows, groups


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--themes", default=ROOT / "theme/research/themes.csv")
    ap.add_argument("--axes", default=ROOT / "theme/research/axes.csv")
    ap.add_argument("--out", default=ROOT / "theme/research/scored.csv")
    ap.add_argument("--top", type=int, default=0, help="上位 N 件を表示する")
    ap.add_argument("--ai-only", action="store_true", help="決定モデルの点を使わず、themes.csv の点だけで計算する（比較用）")
    args = ap.parse_args()

    out, axes, arows, groups = load(args.themes, args.axes, use_dm=not args.ai_only)
    if not out:
        sys.exit(f"{args.themes} にテーマがありません。00_plan.md の列で行を足してください。")
    gcols = [f"g{i}" for i in range(1, len(groups) + 1)]
    cols = ["pos", "id", "track", "design", "cluster", "theme", "total", *gcols, "capped", *axes, "K", "status", "dm_axes", "dm_stale", "flags"]
    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} 件を {args.out} に書いた（合計点の順）。群: " + " / ".join(f"g{i}={g}" for i, g in enumerate(groups, 1)))
    dm_axes = [r["axis"] for r in arows if r.get("source") == "dm"]
    if dm_axes and not args.ai_only:
        stale = [r["id"] for r in out if r["dm_stale"]]
        print(f"決定モデルの点を使う軸: {' '.join(dm_axes)}。" + (f"判定が無いか古いテーマ {len(stale)} 件は AI 採点の点を使った: {' '.join(stale[:12])}"
              f"{' …' if len(stale) > 12 else ''}（python3 tools/judge_themes.py で直る）" if stale else "全テーマに新しい判定がある。"))
    if args.top:
        print(" ".join(["pos", "id", "track", "total", *gcols, "上限2", "theme"]))
        for r in out[: args.top]:
            print(r["pos"], r["id"], r["track"], r["total"], *(r[c] for c in gcols), r["capped"] or "-", r["theme"])


if __name__ == "__main__":
    main()
