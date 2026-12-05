"""Summary of the n=5 timing sample (out_sample_n5.json). Synthetic computation only."""
import json, statistics as st
d = json.load(open("out_sample_n5.json"))
R = d["rows"]
print("wall %.0fs, timeout %ss, workers %d" % (d["wall"], d["timeout"], d["workers"]))
print("-- special families")
for r in R:
    if r["name"] != "uniform":
        print(r["name"], "| k", r["k"], "|", "TIMEOUT" if r.get("timeout") else
              "dim %d facets %d types %s other_classes %s max_coef %d ppl %.2fs" % (r["dim"], r["facets"], r["types"], r["other_classes"], r["max_coef"], r["ppl_sec"]))
U = [r for r in R if r["name"] == "uniform"]
done = [r for r in U if not r.get("timeout")]
to = [r for r in U if r.get("timeout")]
t = sorted(r["ppl_sec"] for r in done)
tt = sorted(r["total_sec"] for r in done)
q = lambda x, p: x[min(len(x) - 1, int(p * len(x)))]
print("-- uniform sample: n=%d done=%d timeout=%d (%.1f%%)" % (len(U), len(done), len(to), 100 * len(to) / len(U)))
print("ppl sec: median %.3f mean %.2f p90 %.2f p95 %.2f max %.2f | sum %.1f" % (st.median(t), st.mean(t), q(t, .9), q(t, .95), t[-1], sum(t)))
print("total sec (ppl + python classification): median %.3f mean %.2f max %.2f | sum %.1f" % (st.median(tt), st.mean(tt), tt[-1], sum(tt)))
f = sorted(r["facets"] for r in done)
print("facets: min %d median %d p90 %d max %d" % (f[0], st.median(f), q(f, .9), f[-1]))
print("families with no type-O facet: %d / %d" % (sum(1 for r in done if r["types"].get("O", 0) == 0), len(done)))
print("families with T/BM only: %d" % sum(1 for r in done if set(r["types"]) <= {"T", "BM"}))
print("max coefficient distribution:", sorted({c: sum(1 for r in done if r["max_coef"] == c) for c in {r["max_coef"] for r in done}}.items()))
print("timeouts k:", sorted(r["k"] for r in to))
N = 611852
print("extrapolation to %d covering orbits: finished share CPU = %.0f h (mean total %.2fs); timeouts expected ~%d families (>%ss each)"
      % (N, N * len(done) / len(U) * st.mean(tt) / 3600, st.mean(tt), N * len(to) / len(U), d["timeout"]))
