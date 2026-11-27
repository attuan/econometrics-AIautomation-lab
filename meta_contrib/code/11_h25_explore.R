# H25 の探索（格は使わない）: 「一流誌らしい文体」（TS）を具体的な文体の質問で説明できるか。
# プロジェクト直下で: Rscript code/11_h25_explore.R  → research/h25_explore.md
# 探索用の標本だけ。確証は code/10_confirm.R confirmatory（ロック後）。log_spec は使わない（未ロックで実データを止めるため）。
source("code/lib/tierlib.R")
d <- read.csv("data/derived/analysis_explore.csv", stringsAsFactors = FALSE)
d <- d[stats::complete.cases(d[, c(STYLE_Q, "TS")]), ]
d$logwords <- log(d$words)
vars <- c(STYLE_Q, "logwords")
r2_ols <- cv_r2(d, "TS", vars)
# logit 尺度でも見る（P が両端に寄るため）
d$TS_logit <- qlogis(pmin(pmax(d$TS, 0.005), 0.995))
r2_logit <- cv_r2(d, "TS_logit", vars)
fit <- lm(as.formula(paste("TS ~", paste(vars, collapse = " + "))), data = d)
z <- scale(d[, vars]); fz <- lm(d$TS ~ z)
b <- coef(fz)[-1]; names(b) <- vars
ord <- order(abs(b), decreasing = TRUE)
# 1問ずつ抜いたときの R2 の下がり幅
drop <- sapply(vars, function(v) r2_ols - cv_r2(d, "TS", setdiff(vars, v)))
qs <- c(ST01="1文目が一般的な問い", ST02="決まり文句の書き出し", ST03="貢献を1文で明示", ST04="結果の成り立つ条件・範囲",
        ST05="主張が強すぎる", ST06="文法の誤り", ST07="主語 we の能動態", ST08="手法名の羅列", ST09="結果の大きさを数値で",
        ST10="有意性で語る", ST11="簡潔", ST12="背景が2文以上", ST13="専門外に難しい記号・用語", ST14="経済学への含意",
        ST15="政策への含意", ST16="既存の手法・研究との対比", ST17="宣伝語", ST18="ぼかした言い方", ST19="題目が主張か問い",
        ST22="手順の列挙", ST23="主な発見が1つ", ST24="専門外にも分かる", logwords="語数（log）")
L <- c("# H25 の探索: 「一流誌らしい文体」は具体的な文体で説明できるか（探索用の標本）", "",
  "> 自動生成（`code/11_h25_explore.R`）。**探索**の結果で、確証ではない。雑誌の格は使っていない。",
  sprintf("> 標本: 探索用 %d 本。目的変数: 決定モデルの「一流誌のような文体ですか」（TS）の P(はい)。", nrow(d)), "",
  "## 結果", "",
  sprintf("- 交差検証の決定係数（OLS、10分割）: **%.2f**（成功基準 0.7 以上、棄却 0.4 未満）", r2_ols),
  sprintf("- 目的変数を logit 尺度にした場合: %.2f", r2_logit), "",
  "## 効いている書き方（標準化した係数。正 = 一流誌らしいと判定されやすい）", "",
  "| 質問 | 中身 | 係数 | 1問抜いたときの R2 の下がり幅 |", "|---|---|---|---|")
for (i in ord[1:12]) L <- c(L, sprintf("| %s | %s | %+.3f | %.3f |", vars[i], qs[vars[i]], b[i], drop[vars[i]]))
L <- c(L, "", "係数は、他の質問を一定にしたときの関連で、因果ではない。質問どうしは相関しているので、個々の係数の大きさは不安定になりうる。")
writeLines(L, "research/h25_explore.md"); cat(L, sep = "\n")
