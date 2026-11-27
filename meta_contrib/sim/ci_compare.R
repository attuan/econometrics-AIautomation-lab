# 段階6: 雑誌の数が少ないときの比の信頼区間と、判定の規則を比べる（合成データだけ）。
# プロジェクト直下で: Rscript sim/ci_compare.R  → data/sim/ci_compare.csv
# 比べる区間:
#   boot   雑誌を格ごとに復元抽出するブートストラップ（パーセンタイル法）。tierlib.R の tier_ratio
#   tdelta 雑誌ごとの割合から格の割合の標準誤差を出し、log(比) にデルタ法、自由度は min(J_num, J_den) - 1 の t 分布
# 比べる判定の規則（H01 型。仮説は「2倍以上」）:
#   A 現行案: 支持 = 点推定 >= 2 かつ 下限 > 1、棄却 = 上限 < 1.2
#   B 区間だけ: 支持 = 下限 > 1.2、棄却 = 上限 < 1.2
#   C 区間だけ（弱）: 支持 = 下限 > 1、棄却 = 上限 < 1.5
set.seed(20261124)
source("code/lib/tierlib.R")
options(run_power_main = FALSE); source("sim/power_tier_ratio.R")  # sim_journals だけを使う（本体は走らせない）

tdelta <- function(d, y, num, den) {
  jt <- journal_table(d, y)
  f <- function(t) { s <- jt$share[jt$tier == t]; c(m = mean(s), se = sd(s) / sqrt(length(s)), J = length(s)) }
  a <- f(num); b <- f(den)
  est <- a["m"] / b["m"]
  se <- sqrt((a["se"] / a["m"])^2 + (b["se"] / b["m"])^2)
  df <- min(a["J"], b["J"]) - 1
  q <- qt(0.975, df)
  c(est = unname(est), lo = unname(exp(log(est) - q * se)), hi = unname(exp(log(est) + q * se)))
}
rule <- function(est, lo, hi, r) switch(r,
  A = if (est >= 2 && lo > 1) "支持" else if (hi < 1.2) "棄却" else "保留",
  B = if (lo > 1.2) "支持" else if (hi < 1.2) "棄却" else "保留",
  C = if (lo > 1) "支持" else if (hi < 1.5) "棄却" else "保留")

grid <- expand.grid(ratio = c(1, 1.5, 2, 3), sigma = c(0.3, 0.6), subset = c(1, 0.4), p_lo = 0.10)
REPS <- 200
res <- list()
for (g in seq_len(nrow(grid))) {
  s <- grid[g, ]
  r <- replicate(REPS, {
    d <- sim_journals(s$p_lo, s$ratio, s$sigma, s$subset)
    b <- tier_ratio(d, "y", 1, 3, B = 500, seed = sample.int(1e6, 1))
    t <- tdelta(d, "y", 1, 3)
    out <- c(cov_boot = b$ci[1] <= s$ratio & s$ratio <= b$ci[2], cov_t = t["lo"] <= s$ratio & s$ratio <= t["hi"])
    for (m in c("boot", "t")) {
      e <- if (m == "boot") c(b$estimate, b$ci) else t
      for (rr in c("A", "B", "C")) {
        j <- rule(e[1], e[2], e[3], rr)
        out[paste0(m, "_", rr, "_sup")] <- j == "支持"; out[paste0(m, "_", rr, "_rej")] <- j == "棄却"
      }
    }
    out
  })
  res[[g]] <- cbind(s, t(rowMeans(r)))
  message(sprintf("ratio=%.1f sigma=%.1f subset=%.1f  被覆 boot=%.2f t=%.2f | 支持 t: A=%.2f B=%.2f C=%.2f | 棄却 t: A=%.2f B=%.2f C=%.2f",
    s$ratio, s$sigma, s$subset, mean(r["cov_boot", ]), mean(r["cov_t.lo", ]),
    mean(r["t_A_sup", ]), mean(r["t_B_sup", ]), mean(r["t_C_sup", ]),
    mean(r["t_A_rej", ]), mean(r["t_B_rej", ]), mean(r["t_C_rej", ])))
}
write.csv(do.call(rbind, res), "data/sim/ci_compare.csv", row.names = FALSE)
