# 段階6: 格の比の仮説（H01・H02・H03・H07・H11・H16）の検出力と、棄却の起きやすさを、合成データで測る。
# プロジェクト直下で: Rscript sim/power_tier_ratio.R
# 合成データだけを使う（実データの結果変数は見ない）。雑誌の数と本数は確証用の標本に合わせる。
# 出力: data/sim/power_tier_ratio.csv、data/sim/papers_sim.csv（10_confirm.R を端から端まで通すための合成データ）
set.seed(20261124)
source("code/lib/tierlib.R")

# 確証用の標本の雑誌ごとの本数（code/02_split.py の出力、2026-11-24）
N_J <- list(`1` = c(210, 210, 210, 210, 210, 210, 210, 165, 185),
            `2` = c(210, 210, 210, 210, 210, 210, 210, 210),
            `3` = c(210, 210, 55, 48, 210, 210))
logit <- function(p) log(p / (1 - p)); inv <- function(x) 1 / (1 + exp(-x))

# 格の割合（p_hi/p_lo の比が ratio）。雑誌ごとのばらつきは logit の尺度で sigma（仮定）
sim_journals <- function(p_lo, ratio, sigma, subset) {
  p <- c(`1` = p_lo * ratio, `2` = p_lo * sqrt(ratio), `3` = p_lo)  # 1 が多い側、3 が少ない側
  out <- list()
  for (t in names(N_J)) for (k in seq_along(N_J[[t]])) {
    n <- max(5, round(N_J[[t]][k] * subset))
    pj <- inv(logit(p[t]) + rnorm(1, 0, sigma))
    out[[length(out) + 1]] <- data.frame(journal = paste0("J", t, "_", k), tier = as.integer(t), y = rbinom(n, 1, pj))
  }
  do.call(rbind, out)
}

RUN_MAIN <- sys.nframe() == 0L || isTRUE(getOption("run_power_main", TRUE))
if (RUN_MAIN && isTRUE(getOption("run_power_grid", TRUE))) {
grid <- expand.grid(p_lo = c(0.05, 0.10, 0.20), ratio = c(1, 1.5, 2, 3), sigma = c(0.3, 0.6),
                    subset = c(1, 0.4), KEEP.OUT.ATTRS = FALSE)
REPS <- 200; B <- 500
res <- list()
for (g in seq_len(nrow(grid))) {
  s <- grid[g, ]
  r <- replicate(REPS, {
    d <- sim_journals(s$p_lo, s$ratio, s$sigma, s$subset)
    tr <- tier_ratio(d, "y", 1, 3, B = B, seed = sample.int(1e6, 1))
    c(est = tr$estimate, lo = tr$ci[1], hi = tr$ci[2],
      sup2 = judge_ratio(tr, 2, 1.2) == "支持", sup15 = judge_ratio(tr, 1.5, 1.1) == "支持",
      rej12 = tr$ci[2] < 1.2, rej11 = tr$ci[2] < 1.1, cover = tr$ci[1] <= s$ratio & s$ratio <= tr$ci[2])
  })
  res[[g]] <- cbind(s, median_est = median(r["est", ]), coverage = mean(r["cover", ]),
                    p_support_2x = mean(r["sup2", ]), p_support_15x = mean(r["sup15", ]),
                    p_reject_12 = mean(r["rej12", ]), p_reject_11 = mean(r["rej11", ]))
  message(sprintf("%2d/%d p_lo=%.2f ratio=%.1f sigma=%.1f subset=%.1f  支持(2倍)=%.2f 棄却(<1.2)=%.2f 被覆=%.2f",
                  g, nrow(grid), s$p_lo, s$ratio, s$sigma, s$subset, mean(r["sup2", ]), mean(r["rej12", ]), mean(r["cover", ])))
}
out <- do.call(rbind, res)
dir.create("data/sim", showWarnings = FALSE, recursive = TRUE)
write.csv(out, "data/sim/power_tier_ratio.csv", row.names = FALSE)
}

if (RUN_MAIN) {
set.seed(20261125)

# 10_confirm.R を通すための合成データ（論文×質問の P を持つ。格の差を少し入れておく）
mk <- function() {
  rows <- list()
  for (t in names(N_J)) for (k in seq_along(N_J[[t]])) {
    n <- N_J[[t]][k]; tt <- as.integer(t)
    rows[[length(rows) + 1]] <- data.frame(openalex_id = paste0("S", t, k, "_", seq_len(n)),
      journal = paste0("J", t, "_", k), tier = tt, tier_draft = tt, year = sample(2015:2024, n, TRUE),
      source = sample(c("openalex", "semanticscholar", "repec"), n, TRUE, prob = c(.8, .1, .1)),
      words = round(exp(rnorm(n, log(150), 0.35))))
  }
  d <- do.call(rbind, rows)
  n <- nrow(d); shift <- c(0.8, 0.3, 0)[d$tier]  # 一流ほど上がる量（合成データの仮定）
  for (q in c(CONTENT_Q, STYLE_Q, "Gd", "TS")) d[[q]] <- inv(rnorm(n, -1, 1.5))
  # 同じ型の質問は、論文ごとの共通の成分で相関させる（実データでも型の中の質問は強く相関する。仮定）
  lat <- function(base) { u <- rnorm(n, base, 1.5); function() inv(u + rnorm(n, 0, 0.6)) }
  for (k in names(TYPE_ITEMS)) {
    base <- switch(k, C1 = -1.5 + shift, X = -1.5 - shift, -1)
    g <- lat(base); for (q in TYPE_ITEMS[[k]]) d[[q]] <- g()
  }
  d$TS <- inv(-2 + 0.8 * qlogis(d$ST03) - 0.6 * qlogis(d$ST02) + 0.5 * shift + rnorm(n, 0, 0.8))
  d
}
write.csv(mk(), "data/sim/papers_sim.csv", row.names = FALSE)
message("完了: data/sim/papers_sim.csv（検出力の表は options(run_power_grid = FALSE) で省ける）")
}
