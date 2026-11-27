# 経済学で高く評価される貢献とは何か：計量経済学の雑誌の格と「渋い問い」

- **問い**: 計量経済学の一流誌の論文は、二流・三流誌の論文と、どんな貢献の型・書き方で違うのか。「渋い問い」が評価されるのはなぜか。
- **トラック**: メタ研究（3トラックのどれにも当たらない。仮に推定量・手法として扱う。`DECISIONS.md` D15）
- **今の段階**: ④結果前論文（ロック前）。判定は標本全体で済み。正解づけ（H23）・言い換え（H22）の点検、ロック前の決定は済み。ロックの承認を待っている
- **ロック**: 未ロック（`python3 tools/lock_pap.py meta_contrib --check`）
- **仮説の状態**: 検証するのは H01, H02, H03, H07, H11, H16, H18, H22, H23, H25（◆③、2026-11-24）。すべて未検証。H25 は探索の結果あり（決定係数0.49、保留の範囲）
- **雑誌の格**: ABDC 2025 で定義（一流 A\* 9誌・二流 A 8誌・三流 B 6誌。`research/journal_tiers.csv`。2026-11-24 人が決定）

## 待ちになっている作業（律速段階）

| 順 | 誰が | 作業 | 所要 | 道具 |
|---|---|---|---|---|
| 1 | 人 | ~~正解づけ80本（H23）~~ 済（2026-11-27）。AUC の中央値0.85 | ― | `research/h23_result.md` |
| 2 | 人 | ~~言い換え20組の内容の照合（H22）~~ 済（2026-11-27）。18組で内容を保つ | ― | `research/para_check_result.md` |
| 3 | 人 | ~~ロック前の決定6点~~ 済（2026-11-27）。コードに入れ、合成データで通した | ― | `paper/main.tex`「判断と次の一手」 |
| 4 | 人 | ロックの承認（◆④） | ― | `python3 tools/lock_pap.py meta_contrib` |
| 5 | AI | 確証の分析 | 数分 | `python3 code/09_build_analysis.py confirm` → `Rscript code/10_confirm.R confirmatory` |

## 処理の流れ

```
00_journals.py → 01_fetch.py → 01b_fill_gaps.py → 02_split.py → 03_judge.py（元の要旨）
                                                               → 07_paraphrase.py → 03_judge.py --text paraphrase → 08_h22.py
04_label_tool.py →（人の正解づけ）→ 05_label_eval.py（H23）→ 05b_thresholds.py（型の線）
06_qa_predicates.py（判定の点検） 11_h25_explore.R（H25 の探索）
09_build_analysis.py → 10_confirm.R（合成データ → 探索 → 確証）
sim/power_tier_ratio.R, sim/ci_compare.R（検出力と区間の点検。合成データ）
```

| 見るもの | 場所 |
|---|---|
| 正本 | `paper/main.tex`（PDF: `paper/main.pdf`） |
| 仮説 DB | `hypotheses/hypotheses.json` |
| 判定の質問（案） | `questions/questions.toml` |
| 正解づけの手順書（H23） | `research/labeling_protocol.md` |
| 判定の点検 | `research/qa_predicates.md` |
| H23 の結果 | `research/h23_result.md` |
| H22 前半の結果（探索） | `research/h22_part1_explore.md` |
| H25 の探索 | `research/h25_explore.md` |
| 雑誌の一覧と要旨の有無 | `code/00_journals.py` → `data/derived/journals_openalex.csv` |
| 着想のメモ | `../theme/research/contribution_types.md` |
| データの来歴と秘匿区分 | `data/README.md` |
| 走らせた推定の全記録 | `log/specs.csv` |
