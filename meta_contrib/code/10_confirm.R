# 確証の分析: 検証する仮説（H01, H02, H03, H07, H11, H16, H18, H25）を、ロックした仕様で推定する。
# プロジェクト直下で: Rscript code/10_confirm.R [synthetic|exploratory|confirmatory]
#   synthetic     合成データ（data/sim/papers_sim.csv。先に Rscript sim/power_tier_ratio.R）で端から端まで通す
#   exploratory   探索用の標本（data/derived/analysis_explore.csv）。ロック前に見てよいのはここだけ
#   confirmatory  確証用の標本（data/derived/analysis_confirm.csv）。ロックの後だけ（log_spec が止める）
# H22（言い換え）と H23（人の正解）は別のスクリプト（08_h22.R、05_label_eval.py）。
# 区間（t 区間）・判定の規則（案 C）・多重検定（Holm を併記）・比較の組（一流対三流が主）・型の線（research/type_thresholds.csv）は
# 2026-11-27 に人が決めた（paper/main.tex「判断と次の一手」）。
suppressMessages(source("code/lib/speclog.R")); source("code/lib/tierlib.R")
args <- commandArgs(trailingOnly = TRUE)
STAGE <- if (length(args)) args[1] else "synthetic"
DATA <- switch(STAGE, synthetic = "data/sim/papers_sim.csv", exploratory = "data/derived/analysis_explore.csv",
               confirmatory = "data/derived/analysis_confirm.csv")
OUT <- sprintf("data/derived/results_%s.csv", STAGE)
if (STAGE == "synthetic") OUT <- "data/sim/results_synthetic.csv"

d <- read.csv(DATA, stringsAsFactors = FALSE)
qcols <- intersect(c(CONTENT_Q, STYLE_Q, "Gd", "TS"), names(d))
d <- d[stats::complete.cases(d[, qcols]), ]
if (!"excluded_kind" %in% names(d)) d$excluded_kind <- ""
d$excluded_kind[is.na(d$excluded_kind)] <- ""
d05 <- add_types(d, thr = 0.5)               # 感度分析: 型の線をすべて0.5
d05 <- d05[d05$excluded_kind == "", ]
d <- add_types(d)                            # 主: 型ごとの線（research/type_thresholds.csv）
d_all <- d                                   # 討論・コメント・回答を含む（感度分析用）
d <- d[d$excluded_kind == "", ]              # 主: 研究論文でない記事を外す（research/exclusions.csv）
message(sprintf("%s: %d 本、%d 誌", DATA, nrow(d), length(unique(d$journal))))

res <- list()
record <- function(h, label, r, verdict, sample, note = "") {
  p1 <- if (!is.null(r$df)) p_one_sided(r) else NA_real_
  res[[length(res) + 1]] <<- data.frame(hypothesis = h, spec = label, estimate = r$estimate, ci_low = r$ci[1], ci_high = r$ci[2],
                                        n = r$n, n_journals = r$n_journals, p_one_sided = p1, p_holm = NA_real_,
                                        verdict = verdict, sample = sample, note = note)
  log_spec(h, STAGE, DATA, label, "格の割合の比（雑誌を等しく重みづけ）", "log(share_num/share_den)", sample,
           n = r$n, estimate = log(r$estimate), se = r$se_log, cluster = "journal", n_clusters = r$n_journals,
           note = sprintf("%s 比=%.3f t区間[%.3f, %.3f] 判定=%s", note, r$estimate, r$ci[1], r$ci[2], verdict))
}

# ---- 比の仮説（主の仕様と感度分析）
RATIO_H <- list(
  list(h = "H01", y = "C1", num = 1, den = 3, rej = 1.5, sub = NULL),
  list(h = "H02", y = "X",  num = 3, den = 1, rej = 1.5, sub = NULL),
  list(h = "H03", y = "C2", num = 1, den = 3, rej = 1.25, sub = NULL),
  list(h = "H07", y = "G",  num = 3, den = 1, rej = 1.5, sub = "applied"),
  list(h = "H11", y = "simonly", num = 3, den = 1, rej = 1.5, sub = "method"),
  list(h = "H16", y = "B",  num = 3, den = 1, rej = 1.25, sub = NULL))
for (H in RATIO_H) {
  dd <- if (is.null(H$sub)) d else d[d[[H$sub]] == 1, ]
  smp <- if (is.null(H$sub)) "全論文" else H$sub
  r <- tier_ratio_t(dd, H$y, H$num, H$den)
  record(H$h, paste0(H$y, " 主"), r, judge_ratio_C(r, H$rej), smp)
  # 感度分析（判定には使わない。結果の頑健さを見る）
  sens <- list(
    "論文を等しく数える" = function() { b <- tier_ratio(dd, H$y, H$num, H$den, weight = "paper", B = 2000); b$se_log <- b$se_log; b },
    "OpenAlex の要旨だけ" = function() tier_ratio_t(dd[dd$source == "openalex", ], H$y, H$num, H$den),
    "経済理論の論文を除く" = function() tier_ratio_t(dd[dd$P3 < 0.5, ], H$y, H$num, H$den),
    "一流対それ以外（二流と三流をまとめる）" = function() tier_ratio_t(merge_lower_tiers(dd), H$y, H$num, H$den),
    "仮の3段階の格（tier_draft）" = function() {
      d2 <- dd[!is.na(dd$tier_draft) & dd$tier_draft %in% 1:3, ]; d2$tier <- d2$tier_draft
      tier_ratio_t(d2, H$y, H$num, H$den) },
    "型の線をすべて0.5" = function() {
      d2 <- if (is.null(H$sub)) d05 else d05[d05[[H$sub]] == 1, ]
      tier_ratio_t(d2, H$y, H$num, H$den) },
    "コメントを残す" = function() {
      da <- d_all[d_all$excluded_kind %in% c("", "comment"), ]
      if (!is.null(H$sub)) da <- da[da[[H$sub]] == 1, ]
      tier_ratio_t(da, H$y, H$num, H$den) })
  if (H$h == "H01") sens[["C1d を除いた型"]] <- function() {
    d2 <- dd; d2$C1 <- as.integer(rowMeans(d2[, c("C1a", "C1b", "C1c")]) >= read_thresholds()[["C1"]]); tier_ratio_t(d2, "C1", H$num, H$den) }
  if (H$h == "H07") sens[["米国を除く"]] <- function() tier_ratio_t(dd, "G_nonUS", H$num, H$den)
  for (nm in names(sens)) {
    r2 <- try(sens[[nm]](), silent = TRUE)
    if (!inherits(r2, "try-error") && is.finite(r2$estimate)) record(H$h, paste0(H$y, " 感度: ", nm), r2, "（感度分析）", smp)
  }
  # 1誌ずつ抜いたときの比の範囲
  lo <- sapply(unique(dd$journal), function(j) tier_ratio_t(dd[dd$journal != j, ], H$y, H$num, H$den)$estimate)
  message(sprintf("  %s 1誌ずつ抜いた比の範囲: %.2f〜%.2f", H$h, min(lo[is.finite(lo)]), max(lo[is.finite(lo)])))
}

# ---- 多重検定: 比の6仮説の主の仕様に Holm 補正の片側 p 値を付ける（判定は補正なしの区間で行う）
main_rows <- which(sapply(res, function(x) grepl(" 主$", x$spec)))
ph <- p.adjust(sapply(res[main_rows], `[[`, "p_one_sided"), method = "holm")
for (k in seq_along(main_rows)) res[[main_rows[k]]]$p_holm <- ph[k]

# ---- H18: 文体の質問に貢献の型の質問を足すと、格の予測がよくなるか（雑誌を1誌ずつ抜く交差検証）
style_vars <- c(STYLE_Q, "TS", "logwords")
content_vars <- setdiff(CONTENT_Q, c("P1", "P2", "P3"))
pb <- lojo_predict(d, style_vars)
pf <- lojo_predict(d, c(style_vars, content_vars))
g <- rho_gain(d, pb, pf, B = 1000)
v18 <- if (g$estimate["gain"] >= 0.05 && g$ci_gain[1] > 0) "支持" else if (g$ci_gain[2] < 0.02) "棄却" else "保留"
res[[length(res) + 1]] <- data.frame(hypothesis = "H18", spec = "順位相関の上がり幅（文体 → 文体＋貢献の型）",
  estimate = g$estimate["gain"], ci_low = g$ci_gain[1], ci_high = g$ci_gain[2], n = sum(is.finite(pb)),
  n_journals = length(unique(d$journal)), p_one_sided = NA, p_holm = NA, verdict = v18, sample = "全論文",
  note = sprintf("ρ(文体)=%.3f ρ(文体＋型)=%.3f", g$estimate["base"], g$estimate["full"]))
log_spec("H18", STAGE, DATA, "格の予測の順位相関の差", "LOJO 交差検証での Spearman ρ の差", "polr(tier ~ 文体) vs polr(tier ~ 文体 + 型)",
         "全論文", n = sum(is.finite(pb)), estimate = g$estimate["gain"], se = g$se_gain, cluster = "journal",
         n_clusters = length(unique(d$journal)), note = sprintf("区間（雑誌ブートストラップ）[%.3f, %.3f] 判定=%s", g$ci_gain[1], g$ci_gain[2], v18))

# ---- H25: 「一流誌らしい文体」（TS）を具体的な文体の質問で説明できるか（格は使わない）
r2 <- cv_r2(d, "TS", c(STYLE_Q, "logwords"))
v25 <- if (r2 >= 0.7) "支持" else if (r2 < 0.4) "棄却" else "保留"
fit <- lm(as.formula(paste("TS ~", paste(c(STYLE_Q, "logwords"), collapse = " + "))), data = d)
top <- sort(abs(coef(fit)[-1]), decreasing = TRUE)[1:5]
res[[length(res) + 1]] <- data.frame(hypothesis = "H25", spec = "TS の交差検証 R2（OLS、10分割）", estimate = r2, ci_low = NA, ci_high = NA,
  n = nrow(d), n_journals = length(unique(d$journal)), p_one_sided = NA, p_holm = NA, verdict = v25, sample = "全論文",
  note = paste("係数の大きい質問:", paste(sprintf("%s(%.2f)", names(top), coef(fit)[names(top)]), collapse = " ")))
log_spec("H25", STAGE, DATA, "TS の P", "交差検証の決定係数", "TS ~ ST01..ST24(ST20,21除く) + log(語数)", "全論文",
         n = nrow(d), estimate = r2, se = NA, note = sprintf("判定=%s", v25))

out <- do.call(rbind, res)
dir.create(dirname(OUT), showWarnings = FALSE, recursive = TRUE)
write.csv(out, OUT, row.names = FALSE)
print(out[out$verdict != "（感度分析）", c("hypothesis", "spec", "estimate", "ci_low", "ci_high", "n", "p_holm", "verdict")], row.names = FALSE)
message("完了: ", OUT)
