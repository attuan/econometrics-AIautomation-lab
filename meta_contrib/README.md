# 経済学で高く評価される貢献とは何か：計量経済学の雑誌の格と「渋い問い」

- **問い**: 計量経済学の一流誌の論文は、二流・三流誌の論文と、どんな貢献の型・書き方で違うのか。「渋い問い」が評価されるのはなぜか。
- **トラック**: メタ研究（3トラックのどれにも当たらない。仮に推定量・手法として扱う。`DECISIONS.md` D15）
- **今の段階**: ⑧監査は済み（2026-12-01、`research/audit-2026-12-01.md`）。次は監査の指摘への対応と、公開・次の仮説の判断（◆⑧）
- **ロック**: ロック済み（1回目、2026-11-27、`prereg/LOCK.json`）。その後の main.tex の変更は結果の箱・状態・更新履歴だけ
- **仮説の状態**（確証、2026-11-27）: 支持 H02（小幅な拡張は三流に多い）・H11（シミュレーションだけの手法論文は三流に多い）・H22・H23。棄却 H18。保留 H01・H03・H07・H16・H25
- **雑誌の格**: ABDC 2025 で定義（一流 A\* 9誌・二流 A 8誌・三流 B 6誌。`research/journal_tiers.csv`。2026-11-24 人が決定）

## 待ちになっている作業（律速段階）

| 順 | 誰が | 作業 | 所要 | 道具 |
|---|---|---|---|---|
| 1 | 人 | ~~正解づけ80本（H23）~~ 済（2026-11-27）。AUC の中央値0.85 | ― | `research/h23_result.md` |
| 2 | 人 | ~~言い換え20組の内容の照合（H22）~~ 済（2026-11-27）。18組で内容を保つ | ― | `research/para_check_result.md` |
| 3 | 人 | ~~ロック前の決定6点~~ 済（2026-11-27）。コードに入れ、合成データで通した | ― | `paper/main.tex`「判断と次の一手」 |
| 4 | 人 | ~~ロックの承認（◆④）~~ 済（2026-11-27） | ― | `prereg/LOCK.json` |
| 5 | AI | ~~確証の分析~~ 済（2026-11-27） | ― | `data/derived/results_confirmatory.csv`、`code/08b_h22_part2.R` |
| 6 | AI | ~~監査（別のエージェント）~~ 済（2026-12-01）。指摘18件。人に上げた点あり | ― | `research/audit-2026-12-01.md` |
| 7 | 人 | 公開・次の仮説の判断（◆⑧） | ― | `paper/main.tex`「判断と次の一手」 |

## 処理の流れ

```
00_journals.py → 01_fetch.py → 01b_fill_gaps.py → 02_split.py → 03_judge.py（元の要旨）
                                                               → 07_paraphrase.py → 03_judge.py --text paraphrase → 08_h22.py → 08b_h22_part2.R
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
