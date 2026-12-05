# 雑誌の格の比較に使う関数（H01・H02・H03・H07・H11・H16・H18・H22・H25）。base R と MASS だけを使う。
# 推定対象の決め方（ロック前の案。paper/main.tex「推定の方法」と同じ）:
#   型の該当: その型の質問の P(はい) の平均が、型ごとの線（research/type_thresholds.csv）以上。線0.5は感度分析
#   格ごとの割合: 雑誌ごとの割合を出し、格の中で雑誌を等しい重みで平均する（主）。論文を等しく数える版は感度分析
#   推論: 雑誌単位の t 区間（デルタ法。tier_ratio_t）が主。ブートストラップ（tier_ratio）は論文を等しく数える感度分析で使う

STYLE_Q <- c(sprintf("ST%02d", c(1:19, 22:24)))  # ST20・ST21（語数）はモデルが数えられないので使わず、語数を入れる
CONTENT_Q <- c("P1", "P2", "P3", "C1a", "C1b", "C1c", "C1d", "Xa", "Xb", "Xc", "Xd",
               "C2a", "C2b", "C2c", "C2d", "Ga", "Gb", "Gc", "Sa", "Sb", "Sc", "Ba", "Bb", "Bc")
TYPE_ITEMS <- list(C1 = c("C1a", "C1b", "C1c", "C1d"), X = c("Xa", "Xb", "Xc", "Xd"),
                   C2 = c("C2a", "C2b", "C2c", "C2d"), G = c("Ga", "Gb", "Gc"), B = c("Ba", "Bb", "Bc"))

# 型ごとの「はい」の線（ロック前の決定 (5)、2026-11-27 人が承認）。正解づけ80本で κ が最大の線（code/05b_thresholds.py）。
# thr = "fixed"（主）なら research/type_thresholds.csv を読む。thr = 0.5 なら全部 0.5（感度分析）
read_thresholds <- function(thr = "fixed", file = "research/type_thresholds.csv") {
  keys <- c(names(TYPE_ITEMS), "S1", "S2", "S3")
  if (is.numeric(thr)) return(setNames(rep(thr, length(keys)), keys))
  t <- read.csv(file, stringsAsFactors = FALSE)
  out <- setNames(t$threshold, t$type)
  miss <- setdiff(keys, names(out)); if (length(miss)) stop("線が無い型: ", paste(miss, collapse = ", "))
  out[keys]
}

add_types <- function(d, thr = "fixed") {
  th <- read_thresholds(thr)
  for (k in names(TYPE_ITEMS)) d[[k]] <- as.integer(rowMeans(d[, TYPE_ITEMS[[k]], drop = FALSE]) >= th[[k]])
  d$method  <- as.integer(d$P1 >= 0.5 & d$P1 >= d$P2 & d$P1 >= d$P3)
  d$applied <- as.integer(d$P2 >= 0.5 & d$P2 > d$P1 & d$P2 >= d$P3)
  d$simonly <- as.integer(d$Sc >= th[["S3"]] & d$Sa < th[["S1"]] & d$Sb < th[["S2"]])
  d$G_nonUS <- as.integer(d$G == 1 & d$Gd < 0.5)
  d$logwords <- log(d$words)
  d
}

# 雑誌ごとの割合と本数
journal_table <- function(d, y) {
  j <- aggregate(d[[y]], list(journal = d$journal, tier = d$tier), function(v) c(mean(v), length(v)))
  data.frame(journal = j$journal, tier = j$tier, share = j$x[, 1], n = j$x[, 2])
}

tier_shares <- function(jt, weight = "journal") {
  sapply(split(jt, jt$tier), function(t)
    if (weight == "journal") mean(t$share) else sum(t$share * t$n) / sum(t$n))
}

# 比 = 格 num の割合 / 格 den の割合。ブートストラップは格ごとに雑誌を復元抽出する
tier_ratio <- function(d, y, num, den, weight = "journal", B = 2000, seed = 20261124) {
  jt <- journal_table(d, y)
  s <- tier_shares(jt, weight)
  est <- unname(s[as.character(num)] / s[as.character(den)])
  set.seed(seed)
  draw <- function(t) {
    x <- jt[jt$tier == t, ]
    idx <- matrix(sample.int(nrow(x), nrow(x) * B, replace = TRUE), B)
    if (weight == "journal") rowMeans(matrix(x$share[idx], B))
    else rowSums(matrix(x$share[idx] * x$n[idx], B)) / rowSums(matrix(x$n[idx], B))
  }
  bs <- draw(num) / draw(den)
  bs_ok <- bs[is.finite(bs)]
  list(estimate = est, ci = unname(quantile(bs_ok, c(0.025, 0.975))), se_log = sd(log(bs_ok[bs_ok > 0])),
       shares = s, n = nrow(d), n_journals = nrow(jt), n_inf = sum(!is.finite(bs)))
}

# 成功基準と棄却条件による判定（比の仮説）
judge_ratio <- function(r, success_at, reject_below) {
  if (r$estimate >= success_at && r$ci[1] > 1) return("支持")
  if (r$ci[2] < reject_below) return("棄却")
  "保留"
}

# H18・H22: 雑誌を1誌ずつ抜く交差検証で、順序ロジットの予測（期待される格）を作る
lojo_predict <- function(d, vars) {
  f <- as.formula(paste("factor(tier, levels = c(3, 2, 1), ordered = TRUE) ~", paste(vars, collapse = " + ")))
  pred <- rep(NA_real_, nrow(d))
  for (j in unique(d$journal)) {
    tr <- d$journal != j
    m <- try(MASS::polr(f, data = d[tr, ], method = "logistic"), silent = TRUE)
    if (inherits(m, "try-error")) next
    p <- predict(m, newdata = d[!tr, ], type = "probs")
    if (is.null(dim(p))) p <- matrix(p, nrow = 1)
    pred[!tr] <- p %*% c(3, 2, 1)  # 期待される格（小さいほど上位）
  }
  pred
}

# 予測の順位相関の差（追加した変数の寄与）と、雑誌を復元抽出するブートストラップの区間（予測は固定）
rho_gain <- function(d, pred_base, pred_full, B = 2000, seed = 20261124) {
  rho <- function(i) {
    a <- suppressWarnings(cor(-pred_full[i], -d$tier[i], method = "spearman"))
    b <- suppressWarnings(cor(-pred_base[i], -d$tier[i], method = "spearman"))
    c(full = a, base = b, gain = a - b)
  }
  ok <- is.finite(pred_base) & is.finite(pred_full)
  est <- rho(which(ok))
  set.seed(seed)
  byj <- split(which(ok), d$journal[ok]); tiers <- sapply(byj, function(i) d$tier[i[1]])
  bs <- replicate(B, {
    pick <- unlist(lapply(split(names(byj), tiers), function(js) sample(js, length(js), replace = TRUE)))
    rho(unlist(byj[pick], use.names = FALSE))["gain"]
  })
  list(estimate = est, ci_gain = unname(quantile(bs, c(0.025, 0.975), na.rm = TRUE)), se_gain = sd(bs, na.rm = TRUE))
}

# H25: 「一流誌らしい文体」（TS）を具体的な文体の質問で説明する。10分割の交差検証の決定係数（格は使わない）
cv_r2 <- function(d, y, vars, k = 10, seed = 20261124) {
  set.seed(seed)
  fold <- sample(rep(seq_len(k), length.out = nrow(d)))
  pred <- rep(NA_real_, nrow(d))
  f <- as.formula(paste(y, "~", paste(vars, collapse = " + ")))
  for (g in seq_len(k)) {
    m <- lm(f, data = d[fold != g, ])
    pred[fold == g] <- predict(m, newdata = d[fold == g, ])
  }
  1 - sum((d[[y]] - pred)^2) / sum((d[[y]] - mean(d[[y]]))^2)
}

# 雑誌単位の t 区間（デルタ法）。格の割合 = 雑誌ごとの割合の平均、その標準誤差 = 雑誌間の標準偏差 / sqrt(J)。
# log(比) の標準誤差をデルタ法で出し、自由度 min(J_num, J_den) - 1 の t 分布で区間を作る。
# 合成データでは、ブートストラップ（被覆 85〜93%）より正直な区間になった（被覆 95〜100%。sim/ci_compare.R）
tier_ratio_t <- function(d, y, num, den) {
  jt <- journal_table(d, y)
  f <- function(t) { s <- jt$share[jt$tier == t]; c(m = mean(s), se = sd(s) / sqrt(length(s)), J = length(s)) }
  a <- f(num); b <- f(den)
  est <- unname(a["m"] / b["m"])
  se <- unname(sqrt((a["se"] / a["m"])^2 + (b["se"] / b["m"])^2))
  df <- unname(min(a["J"], b["J"]) - 1)
  q <- qt(0.975, df)
  list(estimate = est, ci = c(exp(log(est) - q * se), exp(log(est) + q * se)), se_log = se, df = df,
       shares = c(num = unname(a["m"]), den = unname(b["m"])), n = nrow(d), n_journals = nrow(jt))
}

# 判定の規則（案 C。2026-11-27 人が承認）: 支持 = 下限 > 1、棄却 = 上限 < reject_below
judge_ratio_C <- function(r, reject_below) {
  if (r$ci[1] > 1) return("支持")
  if (r$ci[2] < reject_below) return("棄却")
  "保留"
}

# 多重検定（2026-11-27 人が承認）: 判定は補正なしの95%区間。比の6仮説には Holm 補正の片側 p 値を併記する
# 帰無仮説は「比 ≦ 1」、対立仮説は「比 > 1」（どの仮説も、予想する向きの格を分子に置いている）
p_one_sided <- function(r) unname(pt(log(r$estimate) / r$se_log, r$df, lower.tail = FALSE))

# 比較の組の感度分析（2026-11-27 人が承認）: 主は一流対三流。一流対それ以外（二流と三流をまとめて格3とみなす）
merge_lower_tiers <- function(d) { d$tier[d$tier %in% c(2, 3)] <- 3; d }
