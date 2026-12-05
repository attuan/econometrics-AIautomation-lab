# P15 ディープダイブ文献調査（経済学・計量経済学の側）

> 段階2（ディープダイブ）。テーマ P15「RUM の多面体のファセット記述」。トラックは `method`。
> 調査日 2026-12-05。調べたのは AI（未確認の点は 5 節）。線形順序多面体の数学と計算道具は別の調査が担当し、ここでは扱わない。
> 読んだ深さの記号: full＝本文を読んだ／abstract＝要旨だけ／biblio＝書誌だけ。biblio の文献の内容は断定しない。
> 「筆者の見解」と書いた段落は AI の推測であり、出典のある事実ではない。

## 3行で言うと

1. Kono–Saito–Sandroni（以下 KSS）が解いたのは「一部の選択肢の頻度が常に欠け、かつ観測される選択集合の族が上方集合」の場合だけである。任意の族は扱っておらず、付録で「任意の欠測パターンでは H 表現の閉じた形は未知」と明記している。
2. 「任意の族でのファセット記述」や「小さい n での族ごとの全数列挙」を行った経済学の論文は、今回の検索では見つからなかった。ただし**検定の計算**という用途は、Turansick (2025, JET) と Chang–Saito–Zhu (2026年11月, arXiv) が「全選択集合へ持ち上げる」方法で既に迂回している。
3. したがって成果の出口は「検定を速くする」ではなく、「どの族でどの不等式が要るかの分類と、その解釈」になる（筆者の見解）。Saito のグループは 2026年11月に2本を出しており、動きは速い。

## 1. Kono–Saito–Sandroni の内容

読んだ版: arXiv:2302.03913v4（2025-10-05 付、本文と付録 E を full）。<https://arxiv.org/abs/2302.03913>
補助に著者サイトの 2025-11-21 付の版（関連研究の節と定理 3.2 の文面だけ確認）。<https://saito.caltech.edu/documents/32775/unobservable_RU-58.pdf>

### 1.1 掲載の事実

- Crossref に、Kono, Saito, Sandroni "Random Utility with Unobservable Alternatives", *American Economic Review* 116(8), 2850–2882、発行 2026-08、DOI 10.1257/aer.20240712 がある。一次調査の記載と一致する。<https://api.crossref.org/works/10.1257/aer.20240712>
- 同じ著者の EC'23 の抄録（題は "Axiomatization of Random Utility Model with Unobservable Alternatives"、DOI 10.1145/3580507.3597792、1ページ）も Crossref にある。
- openICPSR に "Data and Code for: Random Utility with Unobservable Alternatives"（project 244245）がある。検索結果で題名と URL を見ただけで、中身は未確認。<https://www.openicpsr.org/openicpsr/project/244245/version/V1/view>
- **掲載版そのものは読んでいない。** 以下は arXiv v4 の内容である。

### 1.2 設定

- 選択肢の有限集合 X。観測できない選択肢の集合 X\* ⊆ X。X\* の選択肢は、どの選択集合でも頻度が観測されない。
- 観測される選択集合の族 D ⊆ 2^X ∖ ∅。**D は上方集合と仮定する**（D ∈ D、E ⊇ D なら E ∈ D）。原文（2節）: "Like McFadden (2006), we assume that D is an upper set"。
- 観測される組は M = {(D, x) : D ∈ D, x ∈ D, x は観測可能}。
- つまり欠測は「選択肢の欠測」と「上方集合でない選択集合の欠落」の2種類があり、後者には上方集合という強い制限が付く。二項選択だけ、二項と三項だけ、のような族は上方集合でないので対象外である。

### 1.3 主定理（定理 3.2）

- (a) 不完全データが RUM で合理化できる必要十分条件は次の2つ。
  - (i) 1 < |D| < |X| の全ての (D, x) ∈ M で、Block–Marschak 多項式 K(ρ, D, x) ≥ 0。
  - (ii) D に含まれる全ての「本質的なテスト集合族」C について、C からの観測できる流出の和から、観測できる流入の和を引いたものが非負（式 (2)）。テスト集合族は、観測可能な選択肢の集合 A と、X\* の部分集合の上方集合 E を使って C = {A ∪ E : E ∈ E} と書ける族である。
- (b) (i)(ii) の不等式は互いに独立である。どの1本も、他の全てを満たしながら破るデータが存在する。
- 脚注23: "Geometrically, our theorem delineates all facet-defining inequalities of the random utility polytope."
- 証明の道具は、Fiorini (2004) のネットワークの流れによる定式化と、流れの実行可能性定理（最大流）。(b) の証明が最も込み入っていると著者は書く。
- 命題 3.5: 観測できない選択肢を1つの「外部オプション」にまとめる実証の慣行は、(ii) のうち C が1点集合のもの以外を全て捨てる。
- X\* = ∅ のとき、定理は Falmagne (1978) と McFadden (2005、KSS は 2006 の書籍版を引く) の結果に戻る（脚注22）。Suck (2016) の「k 個以上の選択肢を含む選択集合だけが観測される場合」も特殊例だと KSS は書く（1.2節）。

### 1.4 何を未解決として残したか（原文の引用）

- 1.2節: "It is well known that obtaining a nonredundant characterization of the random utility model with incomplete datasets in general is a challenging problem." 続けて、二項選択だけの場合は "it has been unknown how to obtain a nonredundant characterization of the random utility model since the 1980s; only for the case where the number of alternatives is less than eight" と書く（Reinelt 1993 を引用）。2025-11-21 付の版にも同じ文がある。
- 付録 E.6: "A key challenge with the H-representation is that a closed form expression remains unknown for arbitrary patterns of missing data, whereas the V-representation follows directly from the definition of rationalizability." 続けて "Our contribution in Theorem 3.2 is to explicitly enumerate all facet defining inequalities for a specific structure of data incompleteness."
- 付録 E.3: 任意の M（観測される (D, x) の組が任意）について、McFadden–Richter の公理を一般化した条件（定理 E.5）を与える。ただし不等式は無限個で、冗長を本質的に含むと著者自身が述べる（E.4）。**つまり「任意の欠測での必要十分条件」は既にあり、無いのは「有限で冗長のない（ファセットの）記述」である。**
- 結論の節（5節）は外部オプションの話だけで、今後の課題を挙げていない。「未解決問題」として定式化した文は無い。上の2か所が、残した問いに最も近い記述である。
- E.6 は、H 表現が得られれば検定はモーメント不等式の推論（Andrews–Soares 2010 など）でできると述べ、その性能評価は "beyond the scope of this paper" とする。

### 1.5 「Saito et al. 2025」の正体

- KSS v4 の本文（3.1節）と文献表にあるのは **Liao, Saito, and Sandroni (2025) "Random utility model with aggregated alternatives"**、arXiv:2506.00372 である。arXiv 上の現在の題は "Random Utility with Aggregation"（v3、2026-03-08）。<https://arxiv.org/abs/2506.00372>
- 内容（要旨と KSS の説明による。abstract）: 外部オプションの中身が選択集合ごとに変わり、観測もできない場合を扱う。RUM の検証可能な含意は、まとめた選択肢の上の RUM（ARUM）より大幅に弱くなる。
- **これは「欠測の一般化（任意の族）」ではない。** 一次調査の「同じグループが欠測の一般化を進めている」という記述は、この論文については当たらない。まとめ方（集計）の問題である。
- 掲載誌は Crossref で見つからなかった（2026-12-05、題名と著者で検索）。

### 1.6 KSS が使ったデータ

- 4.3節: McCausland ほか (2020) のくじの実験データ。5つのくじ、141人、各選択集合で6回。全選択集合が観測されるので、くじ 0 と 1 を隠して「観測できない選択肢」を作っている。脚注30: "The dataset is available on the journal's website."

## 2. 近接研究と競合

「距離」は、この問い（観測される選択集合の族が任意のときの、冗長のない不等式の記述）からの近さである。近／中／遠は筆者の見解。

| 年 | 文献 | 何をしたか | この問いとの距離 | 読んだ深さ |
|---|---|---|---|---|
| 2026 | kono2026（AER 116(8)） | 1 節のとおり。上方集合＋選択肢の欠測でファセットを全て与えた | 出発点 | full（arXiv v4） |
| 2025 | turansick2025（JET 226, 105998。arXiv:2303.14249） | 任意の族 X ⊆ 2^X∖∅ を設定に置く。序論: "in general the half-space representation is not known when the analyst observes choice on an arbitrary collection of menus"。全選択集合の H 表現にスラック変数を足して検定を線形計画にし、Fang ほか (2023) の推論に載せる。H 表現に択一定理を当てて、限られた定義域での新しい公理（容量と割当による。モデルに言及しない）を与える | **近**。任意の族を正面から扱うが、ファセットは求めず迂回する。「未知」を明言する2つ目の出典 | full（arXiv v5 の序論・2〜4節・関連研究） |
| 2026 | chang2026（arXiv:2611.19177、2026-11-14） | RUM 検定の射影問題を、BM 不等式と流れの表現で解く（ADMM、列生成、GPU）。既存法の 100〜600 倍。観測される族が任意でも、全選択集合の多面体へ持ち上げれば足りると述べる。25選択肢のデータで 57時間→約25分。脚注: 多面体への所属判定は NP 困難 | **近**（競合の本体）。射影後のファセットは求めないが、「不等式表現が無いと計算できない」という動機を消す | full（要旨・序論・関連研究。本体は目次と該当箇所） |
| 2026 | chang2026b（arXiv:2611.17692） | 上の補足。予算集合の設定（Kitamura–Stoye）の RUM を、多重弧のネットワークの流れで特徴づける | 中 | abstract |
| 2025 | liao2025（arXiv:2506.00372） | 1.5 節のとおり。集計された選択肢 | 中 | abstract（＋KSS の説明） |
| 2026 | caradonna2026（arXiv:2602.19950。arXiv:2408.06547 を吸収） | 確率的選択モデルの識別集合を「入れ替え変換」で特徴づけ、識別集合の不等式と端点を記述。不完全に観測されるデータにも拡張できると述べる | 中。対象は選好分布の識別集合で、選択確率の多面体ではない | abstract（＋該当段落） |
| 2024 | koida2024（arXiv:2403.04328） | 予算集合の設定で、Kitamura–Stoye の双対に当たる量化子のない特徴づけ Ξπ ≥ 1。Chvátal 階数を使う。Turansick (2025) は「H 表現を見つけた」と紹介 | 中。設定が予算集合で、離散選択の任意の族ではない | abstract |
| 2023 | doignon2023（JMP 114） | 全選択集合の多面体で、頂点とファセットの隣接を特徴づけ | 中（既出） | 一次調査のとおり |
| 2022 | sprumont2022（JMP 110, 102710） | KSS が「この問題の難しさを示す最近の論文」として引く。題は正則な確率的選択と三角不等式 | 中 | biblio（内容は KSS と検索結果の二次情報だけ） |
| 2018 | davisstober2018（JMP 87, 1–10） | 線形順序などの順序多面体を、ネットワークの流れの拡張定式化で表す。要旨: 完全な線形記述が知られているのは選択肢 5〜8 個まで | 中。持ち上げの先行例 | abstract |
| 2016 | suck2016（JMP 75, 110–117） | KSS によれば、k 個以上の選択肢を含む選択集合だけが観測される場合を扱う | 中。上方集合の特殊例 | biblio（KSS の説明だけ） |
| 2005 | mcfadden2005 | KSS によれば、上方集合（入れ子）の族を扱う | 中（既出） | biblio |
| 2019 | stoye2019（Econ. Letters 177, 66–68） | McFadden–Richter の定理の短い証明と一般化（題と、Turansick 2025 の紹介による） | 遠〜中。無限個の不等式の側 | biblio |
| 2018, 2021 | kitamura2018, smeulders2021 | 頂点表現による検定と、その列生成（既出）。Turansick (2025) は Smeulders ほかが NP 困難を示したと紹介 | 中 | 一次調査のとおり |
| 2022 | dean2022（arXiv:2212.03931、v4 は 2026-08） | 選択過多の検定。RUM の検定を Kitamura–Stoye の頂点表現で行う。実験の族は「全体集合＋既定の選択肢と1〜2個」で、**限られた族の実例** | 中。応用側の利用者 | full（実験設計の節）／ほかは abstract |
| 2023 | kashaev2023（arXiv:2302.04417） | 動学的 RUM（DRUM）の特徴づけ。Turansick (2025) によれば、限られた定義域での特徴づけに量子もつれの手法を使う | 遠〜中 | abstract |
| 2023 | aguiar2023（QE 14(1), 71–116） | RUM と限定的考慮の検定。大規模オンライン実験 | 遠〜中（応用） | abstract（検索結果の要旨） |
| 2023 | deb2023（REStud 90(2), 707–743） | 顕示価格選好。Chang ほかが統計的定式化の系譜として引く | 遠 | biblio |
| 2023 | fang2023（Econometrica 91(1), 299–327） | 係数が既知の大規模線形系の推論。Turansick (2025) の検定が載る推論の枠組み | 遠（道具） | biblio |
| 2026 | azrieli2026（TE 21(2), 373–401） | 条件付き選択確率でなく、選択と利用可能性の周辺頻度だけが見える場合の検証可能な含意 | 中。別の種類の「限られたデータ」 | abstract（arXiv:2208.08492） |
| 2022 | im2022（Econ. Letters 219, 110786） | 個人が合理化できなくても、集団は確率的に合理化できる。標本抽出との関係 | 遠 | abstract（arXiv 版） |
| 2023 | petri2023（GEB 138, 311–320） | 単一交差 RUM の、二項選択だけでの公理化（KSS の紹介） | 中。二項選択だけで解ける部分クラスの例 | biblio |
| 2017 | apesteguia2017（Econometrica 85(2), 661–674） | 単一交差 RUM | 遠 | biblio |
| 2024 | chambers2024b（TE 19(3), 1087–1117） | 複数主体の RUM（相関のある選択）。KSS は「不完全データは扱わない」と分類 | 遠 | biblio |
| 2019 | jagabathula2019（Management Science） | Chang ほかが RUM 検定の計算面の研究として引く | 遠〜中 | biblio |
| 1989, 1990 | fishburn1989, cohen1990, gilboa1990 | 二項選択の必要条件と、その不十分さ（題と Turansick 2025 の文献表による） | 数学側と重複。ここでは書誌だけ | biblio |

### 2.1 「任意の族でのファセット記述」「小さい n の全数列挙」は既にあるか

- **見つからなかった。** 検索先と検索語は次のとおり（2026-12-05）。無いことの証明ではない。
  - arXiv API: `abs:"random utility" AND (polytope OR facet)`、`"random utility" AND "Block-Marschak"`、`"random utility" AND ("limited data" OR "incomplete data" OR "limited domain" OR "missing" OR "unobserved menus")`（econ.\*）、`"stochastic rationality" OR "McFadden-Richter" OR "random utility hypothesis"`、`"linear ordering polytope" OR "binary choice polytope" OR "multiple choice polytope"`、著者 Saito_Kota／Turansick／Doignon／Kashaev_Nail／Rehbeck、econ.TH と econ.EM の "random utility" OR "stochastic choice" の新着70件（2023-02〜2026-11）。
  - ウェブ検索: "random utility" facet "missing menus"／"unobserved menus"／"arbitrary collection of menus"／"limited domain"、"binary and ternary" facets porta／lrs／polymake、SSRN 2026 "Block-Marschak" など6通り。
  - Crossref: 題名と著者で約70件を照合。
- 最も近い既存の結果は次の3つである。
  - 上方集合の族（McFadden 2005、Suck 2016、KSS）。ファセットまで分かっている。
  - 二項選択だけの族（線形順序多面体）。n ≤ 7 まで（数学側の調査が担当）。
  - 任意の族での、冗長を含む必要十分条件（McFadden–Richter、KSS の定理 E.5、Turansick 2025 の公理）。
- **Li (2021) "An axiomatization of stochastic utility" は、Crossref と arXiv の題名検索で見つからなかった。** 存在を確かめられないので、文献表に入れていない。
- SSRN は直接検索していない（ウェブ検索ごしに見ただけ）。

### 2.2 競合と動きの速さ

- Saito（Caltech）のグループ: 2022 Doignon–Saito、2023 KSS（arXiv）、2025 Liao–Saito–Sandroni、2026-08 AER 掲載、2026-11 Chang–Saito–Zhu を2本。3年半で5本。
- Chang–Saito–Zhu の謝辞は、数学的な議論の提案・原稿・実装に ChatGPT と Claude Code を使ったと明記する（arXiv:2611.19177v2、1ページ目の脚注）。**このグループは既に AI を使って同じ多面体を扱っている。**
- 同論文は、頂点表現でない定式化の拡張（支配関係による順位の制限、選択の型の追加、共起グラフによる簡略化）も付録に持つ。射影後のファセットの分類には触れていない（目次と該当箇所の確認による）。
- Turansick（Bocconi）: 2022 JET、2025 JET、2025 GEB（Chambers と）、2026-02 Caradonna と、2026-10 "Revealing Structured Heterogeneity"（arXiv:2610.20441、題名だけ確認）。識別と検定が中心で、ファセットの分類は出していない。
- 筆者の見解: 任意の族のファセットを「閉じた形で」出す競争は起きていない。難しいと全員が書き、持ち上げで迂回している。小さい n の列挙と分類は空いているが、Saito のグループが次に手を付けてもおかしくない位置にある。

## 3. 何が成果になるか

### 3.1 どの雑誌に載っているか（Crossref で確認した掲載先）

| 雑誌 | この分野の掲載例 |
|---|---|
| American Economic Review | KSS (2026) |
| Econometrica | Kitamura–Stoye (2018)、Smeulders ほか (2021)、Apesteguia–Ballester–Lu (2017)、Fang ほか (2023)、Barberà–Pattanaik (1986) |
| Journal of Economic Theory | Turansick (2022, 2025) |
| Theoretical Economics | Chambers–Masatlioglu–Turansick (2024)、Azrieli–Rehbeck (2026) |
| Games and Economic Behavior | Chambers–Turansick (2025)、Petri (2023) |
| Review of Economic Studies | Deb ほか (2023) |
| Quantitative Economics | Aguiar ほか (2023)、Feldman–Rehbeck (2022) |
| Economic Journal | McCausland ほか (2020) |
| Economics Letters | Stoye (2019)、Im–Rehbeck (2022)、Fishburn–Falmagne (1989) |
| Journal of Mathematical Psychology | Falmagne (1978)、Fiorini (2004)、Suck (2016)、Davis-Stober ほか (2018)、Sprumont (2022)、Doignon–Saito (2023) |
| ACM EC（抄録） | KSS (2023)、Turansick (2024) |

- 多面体そのものの構造（隣接、ファセットの族）は、経済学者が著者でも Journal of Mathematical Psychology に出ている（Doignon–Saito）。経済学の総合誌に載ったのは、実証の慣行への含意（外部オプション）を付けた KSS である。

### 3.2 計算機で見つけた結果が論文になった前例

- 確認できたのは社会選択の系列である（Crossref で書誌を照合。計算機支援であることは題名と検索結果の要約による。本文は未読）。
  - Tang–Lin (2009) "Computer-aided proofs of Arrow's and other impossibility theorems", *Artificial Intelligence* 173(11)。
  - Brandl–Brandt–Suksompong (2016), *Economics Letters* 141, 44–47。
  - Brandt–Geist–Peters (2017) "Optimal bounds for the no-show paradox via SAT solving", *Mathematical Social Sciences* 90, 18–27。
  - Brandl–Brandt–Eberl–Geist (2018) "... via SMT solving", *Journal of the ACM* 65(2)。
- **JET・TE・GEB・Econometrica で、計算機が見つけた不等式や分類を主結果にした論文は確認できなかった。** ウェブ検索1回（"computer-aided" "SAT solver" と雑誌名）では、この系列は計算機科学と社会選択の雑誌に出ているという結果だった。無いことの証明ではない。
- RUM の周辺では、多面体のファセットを計算機で列挙して使う伝統は数理心理学にある（Davis-Stober ほか 2018 の要旨が「5〜8 個まで」と述べる）。経済学の理論誌での前例は確認できていない。
- 筆者の見解: 経済学の理論誌に出すなら、列挙結果そのものでなく、列挙から見つけた不等式の一般の n での証明と、KSS の命題 3.5 のような「実証の慣行が何を捨てているか」の含意が要る。列挙と分類だけなら Journal of Mathematical Psychology か Mathematical Social Sciences、あるいはデータ・コードつきの公開物が現実的である。

### 3.3 頂点表現でなく不等式表現が要る場面はあるか

出典のある事実:

- KSS の E.6 は、H 表現なら「破れた不等式を1本見つければ棄却できる」ので実用的だと主張する。頂点表現は ∆(L) の探索が要り重いとする。
- Turansick (2025) の要旨は、Kitamura–Stoye の計算負荷の多くは「錐を面でなく頂点で定義すること」から来ると述べる。
- Chang–Saito–Zhu (2026) は、既存の計算法は全て頂点表現に頼ると述べ、BM 表現と流れの表現で 100〜600 倍の高速化を報告する。25選択肢のデータで 57時間が約25分になったとする。
- ただし両者とも、**射影後の多面体のファセットは使っていない**。全選択集合の多面体（変数 n·2^(n−1) 個）へ持ち上げる。Chang ほかは、メモリの制約で BM 法は 24 選択肢、流れの列生成は 35 選択肢までと書く。
- Dean ほか (2022) の最終版が小さいデータを使ったのは、25選択肢のデータが計算上難しかったことが大きいと Chang ほかは書く（脚注3）。
- KSS は、冗長のなさを使って「外部オプションの方法がどの含意を捨てるか」を特定した（脚注5、命題 3.5 の後の議論）。冗長があるとこの解釈はできないと述べる。

筆者の見解:

- 計算の速さだけなら、射影後のファセットは要らなくなった。持ち上げで足りる。「ファセットが無いと検定できない」という動機は 2026年11月の時点で弱い。
- 不等式表現が残す価値は3つある。①解釈（どの不等式が破れたか、どの含意がデータの欠け方で失われるか）。②実験設計（どの選択集合を足せば、どの不等式が検定可能になるか）。③モーメント不等式による推論と検出力の比較。③は KSS が「範囲外」として残しており、誰も性能を評価していない。
- 一般の族は二項選択だけの場合を含むので、全ての族に通じる閉じた形は望めない（線形順序多面体の難しさをそのまま含む）。現実的な問いは「BM 型と KSS 型の不等式で尽くされる族はどれか」「尽くされない最小の族は何か」の分類である。

## 4. 公開の実験データ

調べただけで、どれも取得していない。秘匿区分は、公開が確認できたものだけ T0 の候補である（人が利用条件を確かめる必要がある）。

| データ | 選択集合の族 | 規模 | 入手先・公開条件 | 確認の深さ |
|---|---|---|---|---|
| McCausland ほか (2020), *Economic Journal* 130(625), DOI 10.1093/ej/uez039 | 5つのくじの、2個以上の部分集合 26 個すべて（全選択集合） | 141人、各集合6回 | 論文: 補足資料に E-Prime2 のコードと生データを含むと記す。KSS の脚注30: 雑誌のサイトで入手できる。利用条件は未確認 | 著者サイトの原稿を full（設計の節）。補足資料は未取得 |
| McCausland–Marley–Davis-Stober "A population choice experiment for testing axioms of stochastic discrete choice"（原稿 2024-07-29） | 32 の領域、各5個の対象、26 個の部分集合すべて。完全な被験者間計画 | 各選択集合40人、計1040人（回答完了は1042人）、33,280試行 | 原稿は GitHub <https://github.com/mccauslw/Population> の "Supplementary materials" に資料を置くと記す。生データの有無とライセンスは未確認。掲載誌は Crossref で見つからず | 著者サイトの原稿を full（要旨・設計の節） |
| Dean–Ravindran–Stoye (2022), arXiv:2212.03931 | **限られた族**: 12個＋既定の選択肢。全体集合と、「既定＋1個か2個」の 78 集合 | MTurk、1832人、各人が小集合9個と全体集合 | 公開の記載は本文の検索では見つからず。Chang ほか (2026) は著者から提供を受けたと謝辞に書く。25選択肢の予備データも同様。**公開データではない可能性が高い** | full（4.1節）。公開条件は未確認 |
| KSS の再現パッケージ | McCausland ほかのデータを加工したもの（推測） | — | openICPSR project 244245。中身と利用条件は未確認 | 検索結果の題名だけ |
| Aguiar ほか (2023), QE 14(1) | 未確認（大規模オンライン実験と要旨にある） | 未確認 | QE の補足資料のページがある <https://www.econometricsociety.org/publications/quantitative-economics/online/supplemental-material/2023/01/01/Random-utility-and-limited-consideration>。中身は未確認 | abstract |
| Apesteguia–Ballester (2021), JEEA 19(2), DOI 10.1093/jeea/jvaa016 | 未確認（要旨は「実験データで例示」とだけ述べる） | 未確認 | 公開の有無は未確認 | abstract |
| Feldman–Rehbeck (2022), QE 13(2)／Krajbich ほか (2012) | Chang ほか (2026) が共起グラフの例として使う。後者は二項選択 300 回と記す | 未確認 | 未確認 | Chang ほかの本文の言及だけ |
| Regenwetter–Dana–Davis-Stober (2011), *Psych. Review* 118(1) | 二項選択（題と Chang ほかの引用による） | 未確認 | 未確認 | biblio |

- 依頼文の例にあった「Apesteguia–Ballester–Lu 2017」は理論論文（単一交差 RUM、Econometrica）で、実験データの出所としては確認できなかった。同じ著者の実験データは Apesteguia–Ballester (2021) の可能性があるが、未確認である。
- 筆者の見解: 全選択集合が観測される McCausland の2つのデータは、任意の族を「隠して作る」ことができる（KSS がそうした）。族ごとのファセットの検出力を比べる用途には、限られた族の実データより使いやすい。

## 5. 未確認の点

1. **AER 掲載版を読んでいない。** 定理の番号と文面が arXiv v4 と同じかは未確認。2025-11-21 付の著者版では定理 3.2 と「challenging problem」の文が同じであることだけ確かめた。
2. KSS の定理 3.2(b) と付録の証明は追っていない。主張を本文から写しただけである。
3. McFadden (2005)、Suck (2016)、Sprumont (2022)、Stoye (2019) は本文を読んでいない。内容は KSS・Turansick・Chang ほかの紹介による。特に「上方集合なら BM の非負で足りる」という整理は Chang ほかの記述（"McFadden [2005] and Suck [2016] show that the characterization remains valid for incomplete datasets provided the menu collection has a nested (upper-set) structure"）による。
4. Li (2021) "An axiomatization of stochastic utility" は見つからなかった（Crossref、arXiv の題名検索）。題名か著者が違う可能性がある。
5. Liao–Saito–Sandroni、Dean–Ravindran–Stoye、Caradonna–Turansick、Koida–Shirai、Kashaev ほか、McCausland–Marley–Davis-Stober の掲載誌は Crossref で見つからなかった。未掲載か、題が変わったかは不明。
6. 計算機支援の特徴づけが JET・TE・GEB・Econometrica に載った前例は、ウェブ検索1回で見つからなかっただけである。網羅的には調べていない。
7. 公開データの利用条件（ライセンス、再配布の可否）はどれも確かめていない。使う前に人が確かめ、`data/README.md` に区分を書く必要がある。
8. Chang–Saito–Zhu (2026) の本体（アルゴリズム、数値実験、付録 A.4 の拡張）は目次と該当箇所だけ読んだ。「射影後のファセットを扱っていない」は、目次・序論・関連研究と "facet" の語の検索による。
9. SSRN、NBER、RePEc の新着は直接検索していない。学会報告（RUD、EC、D-TEA の 2026年）も見ていない。
10. `resolve_refs.py` の結果について: fang2023 は SSRN 版の DOI（10.2139/ssrn.3695284）に当たった。掲載版は Econometrica 91(1), 299–327、DOI 10.3982/ecta18979 が Crossref にある。統合の前に人が直す必要がある。jagabathula2019 の年は Crossref では 2018-08（オンライン公開）である。mccausland2024 は見つからなかった（`dd_P15_econ_unresolved.tsv`）。
11. 一次調査（`theme/research/open_problems.md` の P15 節）への訂正の候補: ①KSS の定理は「上方集合」に加えて「選択肢の欠測」を扱う点は一次調査のとおり。②「Saito et al. (2025)」は Liao–Saito–Sandroni で、欠測の一般化ではなく集計の問題である。③競合に Chang–Saito–Zhu (2026-11) と Turansick (2025, JET) を足す必要がある。既存ファイルは変更していない。

## 出典 URL の一覧

- KSS arXiv v4: <https://arxiv.org/abs/2302.03913>／著者版: <https://saito.caltech.edu/documents/32775/unobservable_RU-58.pdf>／Crossref: DOI 10.1257/aer.20240712
- Liao–Saito–Sandroni: <https://arxiv.org/abs/2506.00372>
- Turansick (2025): <https://arxiv.org/abs/2303.14249>、DOI 10.1016/j.jet.2025.105998
- Chang–Saito–Zhu: <https://arxiv.org/abs/2611.19177>、<https://arxiv.org/abs/2611.17692>
- Caradonna–Turansick: <https://arxiv.org/abs/2602.19950>、<https://arxiv.org/abs/2408.06547>
- Koida–Shirai: <https://arxiv.org/abs/2403.04328>
- Dean–Ravindran–Stoye: <https://arxiv.org/abs/2212.03931>
- Kashaev ほか: <https://arxiv.org/abs/2302.04417>
- Davis-Stober ほか: <https://arxiv.org/abs/1710.02679>
- Azrieli–Rehbeck: <https://arxiv.org/abs/2208.08492>／Im–Rehbeck: <https://arxiv.org/abs/2102.03436>
- McCausland ほか (2020): <https://mccauslw.github.io/papers/McCaDaviMarlParkBrow.pdf>／McCausland–Marley–Davis-Stober (2024): <https://mccauslw.github.io/papers/McCaMarlDavi24.pdf>
- 書誌の照合: Crossref API（<https://api.crossref.org/works>）と arXiv API（<https://export.arxiv.org/api/query>）、2026-12-05
