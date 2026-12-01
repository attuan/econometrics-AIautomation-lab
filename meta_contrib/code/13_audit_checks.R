# 監査（2026-12-01）での再計算。すべて「探索」（ロック後に、結果を見てから足した点検）。判定には使わない。
# プロジェクト直下で: Rscript code/13_audit_checks.R  → data/derived/audit_checks.csv、log/specs.csv（stage = exploratory）
# 見ること:
#   (1) 1誌ずつ抜いたときの比の区間（本文に数値があるのに、記録が無かった）
#   (2) 二流対一流の比（「一流誌の特徴」と言えるか）
#   (3) H02 を論文の種類の中で見る（X は「応用論文らしさ」を測っているだけではないか）
#   (4) H18・H22 の指標の点検: 雑誌を1誌ずつ抜く交差検証の「期待される格」は、抜いた雑誌の格と逆向きにずれる。
#       情報の無い変数でも順位相関が大きく負になる。切片のずれを含まない線形予測子でも測る
#   (5) H18 の土台のモデルの中身（TS だけ、TS を除く文体、貢献の型だけ）
suppressMessages(source("code/lib/speclog.R")); source("code/lib/tierlib.R")
DATA <- "data/derived/analysis_confirm.csv"
d <- read.csv(DATA, stringsAsFactors = FALSE)
qcols <- intersect(c(CONTENT_Q, STYLE_Q, "Gd", "TS"), names(d))
d <- d[stats::complete.cases(d[, qcols]), ]
d$excluded_kind[is.na(d$excluded_kind)] <- ""
d <- add_types(d); d <- d[d$excluded_kind == "", ]
m <- d[d$method == 1, ]; a <- d[d$applied == 1, ]

res <- list()
rec_ratio <- function(h, label, dd, y, num, den, sample) {
  r <- tier_ratio_t(dd, y, num, den)
  res[[length(res) + 1]] <<- data.frame(hypothesis = h, check = label, estimate = r$estimate, ci_low = r$ci[1], ci_high = r$ci[2], n = r$n)
  log_spec(h, "exploratory", DATA, label, "格の割合の比（雑誌を等しく重みづけ）", "log(share_num/share_den)", sample,
           n = r$n, estimate = log(r$estimate), se = r$se_log, cluster = "journal", n_clusters = r$n_journals,
           note = sprintf("監査 2026-12-01 比=%.3f t区間[%.3f, %.3f]", r$estimate, r$ci[1], r$ci[2]))
}
rec_val <- function(h, label, est, lo = NA, hi = NA, note = "") {
  res[[length(res) + 1]] <<- data.frame(hypothesis = h, check = label, estimate = est, ci_low = lo, ci_high = hi, n = nrow(d))
  log_spec(h, "exploratory", DATA, label, "LOJO 交差検証での Spearman ρ", "polr、雑誌を1誌ずつ抜く", "全論文",
           n = nrow(d), estimate = est, se = NA, cluster = "journal", n_clusters = length(unique(d$journal)),
           note = sprintf("監査 2026-12-01 %s 区間[%.3f, %.3f]", note, lo, hi))
}

# (1) 1誌ずつ抜く: 下限が最も小さくなる2誌
for (S in list(list("H02", d, "X", "全論文"), list("H11", m, "simonly", "method"))) {
  lo <- sapply(unique(S[[2]]$journal), function(j) tier_ratio_t(S[[2]][S[[2]]$journal != j, ], S[[3]], 3, 1)$ci[1])
  for (j in names(sort(lo))[1:2]) rec_ratio(S[[1]], paste0(S[[3]], " 1誌抜き: ", j), S[[2]][S[[2]]$journal != j, ], S[[3]], 3, 1, S[[4]])
}
# (2) 二流対一流
rec_ratio("H02", "X 二流対一流", d, "X", 2, 1, "全論文")
rec_ratio("H11", "simonly 二流対一流", m, "simonly", 2, 1, "method")
# (3) H02 を論文の種類の中で
rec_ratio("H02", "X 三流対一流（手法論文の中）", m, "X", 3, 1, "method")
rec_ratio("H02", "X 三流対一流（応用論文の中）", a, "X", 3, 1, "applied")

# (4)(5) 順位相関の指標
sv <- c(STYLE_Q, "TS", "logwords"); cv <- setdiff(CONTENT_Q, c("P1", "P2", "P3"))
set.seed(1); d$noise <- rnorm(nrow(d))
rho_e <- function(p) cor(p, d$tier, method = "spearman")        # 期待される格（本文と同じ指標）
rec_val("H18", "指標の点検: 情報の無い変数だけの ρ（期待される格）", rho_e(lojo_predict(d, "noise")), note = "0 になるはずが負になる")
lojo_lp <- function(d, vars) {  # 線形予測子（大きいほど上位）。抜いた雑誌による切片のずれを含まない
  f <- as.formula(paste("factor(tier, levels = c(3, 2, 1), ordered = TRUE) ~", paste(vars, collapse = " + ")))
  pred <- rep(NA_real_, nrow(d))
  for (j in unique(d$journal)) {
    tr <- d$journal != j
    fit <- MASS::polr(f, data = d[tr, ], method = "logistic")
    pred[!tr] <- as.matrix(d[!tr, vars, drop = FALSE]) %*% coef(fit)
  }
  pred
}
rho_l <- function(p, i = seq_len(nrow(d))) cor(p[i], -d$tier[i], method = "spearman")
ls <- lojo_lp(d, sv); lf <- lojo_lp(d, c(sv, cv))
set.seed(20261124)
byj <- split(seq_len(nrow(d)), d$journal); tj <- sapply(byj, function(i) d$tier[i[1]])
bs <- replicate(1000, {
  i <- unlist(byj[unlist(lapply(split(names(byj), tj), function(js) sample(js, length(js), replace = TRUE)))])
  rho_l(lf, i) - rho_l(ls, i)
})
q <- quantile(bs, c(0.025, 0.975))
rec_val("H18", "線形予測子での上がり幅（文体 → 文体＋型）", rho_l(lf) - rho_l(ls), q[1], q[2],
        sprintf("ρ(文体)=%.3f ρ(文体＋型)=%.3f", rho_l(ls), rho_l(lf)))
rec_val("H18", "線形予測子の ρ: TS だけ", rho_l(lojo_lp(d, "TS")))
rec_val("H18", "線形予測子の ρ: TS を除く文体", rho_l(lojo_lp(d, setdiff(sv, "TS"))))
rec_val("H18", "線形予測子の ρ: 貢献の型だけ", rho_l(lojo_lp(d, cv)))
rec_val("H18", "線形予測子の ρ: TS を除く文体＋貢献の型", rho_l(lojo_lp(d, c(setdiff(sv, "TS"), cv))))

out <- do.call(rbind, res)
write.csv(out, "data/derived/audit_checks.csv", row.names = FALSE)
out$estimate <- round(out$estimate, 3); out$ci_low <- round(out$ci_low, 3); out$ci_high <- round(out$ci_high, 3)
print(out, row.names = FALSE)
