# H22 後半: 言い換えた要旨の判定で、格の予測の順位相関がどれだけ下がるか（確証用。ロック後だけ）。
# プロジェクト直下で: Rscript code/08b_h22_part2.R [confirmatory|exploratory]
# モデルは H18 の「文体＋貢献の型」と同じ順序ロジット（雑誌を1誌ずつ抜く交差検証）。
# 下がり幅 = ρ(元の要旨の判定) − ρ(言い換えた要旨の判定)。区間は雑誌を格の中で復元抽出するブートストラップ（予測は固定）。
# 成功基準: 下がり幅が0.05以下（かつ内容の相関の中央値0.8以上は 08_h22.py）。棄却: 下がり幅が0.15を超える。
# 0.05以下・0.15超の判定は点推定で行う（ロックした文どおり）。区間は併記する。
suppressMessages(source("code/lib/speclog.R")); source("code/lib/tierlib.R")
args <- commandArgs(trailingOnly = TRUE)
STAGE <- if (length(args)) args[1] else "confirmatory"
DATA <- switch(STAGE, exploratory = "data/derived/analysis_explore.csv", confirmatory = "data/derived/analysis_confirm.csv")

d <- read.csv(DATA, stringsAsFactors = FALSE)
d$excluded_kind[is.na(d$excluded_kind)] <- ""
d <- d[d$excluded_kind == "", ]
# 言い換えた要旨の判定（縦長）を横長にする
pl <- read.csv("data/derived/predicates_para.csv", stringsAsFactors = FALSE)
pl <- pl[pl$openalex_id %in% d$openalex_id, ]
pw <- reshape(pl[, c("openalex_id", "qid", "p")], idvar = "openalex_id", timevar = "qid", direction = "wide")
names(pw) <- sub("^p\\.", "", names(pw))
qs <- intersect(c(CONTENT_Q, STYLE_Q, "Gd", "TS"), names(pw))
dp <- merge(d[, c("openalex_id", "journal", "tier", "words")], pw[, c("openalex_id", qs)], by = "openalex_id")
d <- d[match(dp$openalex_id, d$openalex_id), ]
ok <- stats::complete.cases(d[, qs]) & stats::complete.cases(dp[, qs])
d <- d[ok, ]; dp <- dp[ok, ]
d <- add_types(d); dp <- add_types(dp)
message(sprintf("%s: %d 本、%d 誌", DATA, nrow(d), length(unique(d$journal))))

vars <- c(STYLE_Q, "TS", "logwords", setdiff(CONTENT_Q, c("P1", "P2", "P3")))
p_orig <- lojo_predict(d, vars)
p_para <- lojo_predict(dp, vars)
g <- rho_gain(d, pred_base = p_para, pred_full = p_orig, B = 1000)  # gain = ρ(元) − ρ(言い換え) = 下がり幅
drop <- unname(g$estimate["gain"])
v <- if (drop <= 0.05) "支持（後半）" else if (drop > 0.15) "棄却" else "保留"
msg <- sprintf("ρ(元)=%.3f ρ(言い換え)=%.3f 下がり幅=%.3f 区間[%.3f, %.3f] 判定=%s",
               g$estimate["full"], g$estimate["base"], drop, g$ci_gain[1], g$ci_gain[2], v)
log_spec("H22", STAGE, DATA, "格の予測の順位相関の下がり幅", "ρ(元の判定) − ρ(言い換えた判定)",
         "polr(tier ~ 文体 + 型)、LOJO", "全論文", n = nrow(d), estimate = drop, se = g$se_gain,
         cluster = "journal", n_clusters = length(unique(d$journal)), note = msg)
out <- data.frame(hypothesis = "H22", spec = "後半: 予測の順位相関の下がり幅", rho_orig = g$estimate["full"],
                  rho_para = g$estimate["base"], drop = drop, ci_low = g$ci_gain[1], ci_high = g$ci_gain[2],
                  n = nrow(d), verdict = v)
write.csv(out, sprintf("data/derived/h22_part2_%s.csv", STAGE), row.names = FALSE)
message(msg)
