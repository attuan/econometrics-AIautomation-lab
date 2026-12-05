"""Step 3 (verification). Synthetic combinatorial computation only.
usage: python 01_verify.py [max_n_binary]
"""
import sys, itertools, json, time
from collections import Counter
import numpy as np
from rum import *

maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 5
LIT = {3: 8, 4: 20, 5: 40, 6: 910, 7: 87472}
out = {"binary": [], "full": []}


def rank_check(res, n):
    """float check: every facet's tight vertices span affine dim-1."""
    D = res["D"]
    V = np.array([vertex(o, D) for o in orders(n)], dtype=float)
    bad = 0
    for f in res["facets"]:
        idx = [i for i in range(len(V)) if f["mask"] >> i & 1]
        W = V[idx]
        r = np.linalg.matrix_rank(W[1:] - W[0]) if len(W) > 1 else 0
        if r != res["dim"] - 1:
            bad += 1
    return bad


print("== binary family (linear ordering polytope) ==")
for n in range(3, maxn + 1):
    D = list(itertools.combinations(range(n), 2))
    t = time.perf_counter()
    r = hrep(D, n)
    el = time.perf_counter() - t
    types = Counter(f["type"] for f in r["facets"])
    classes = Counter(canon_ineq(f["terms"], f["rhs"], n) for f in r["facets"]) if n <= 6 else {}
    bad = rank_check(r, n) if n <= 6 else None
    row = dict(n=n, dim=r["dim"], dim_expected=r["dim_expected"], vertices=r["n_vert"],
               facets=r["n_facets"], literature=LIT[n], match=r["n_facets"] == LIT[n],
               types=dict(types), n_classes=len(classes), rank_bad=bad, sec=round(el, 3),
               classes=[(show_canon(k), v) for k, v in sorted(classes.items(), key=lambda kv: kv[0])])
    out["binary"].append(row)
    print({k: v for k, v in row.items() if k != "classes"})
    for s, v in row["classes"][:12]:
        print("    x%d  %s" % (v, s))

print("== full family (Falmagne / Block-Marschak) ==")
for n in (3, 4, 5):
    if n == 5 and maxn < 5:
        continue
    D = subsets_ge2(n)
    t = time.perf_counter()
    r = hrep(D, n)
    el = time.perf_counter() - t
    types = Counter(f["type"] for f in r["facets"])
    # which BM polynomials are facets, by |A|
    bysize = Counter(len(f["label"][1]) for f in r["facets"] if f["type"] in ("BM", "T"))
    # all BM polynomials (a in A, 1<=|A|<=n): valid? facet?
    kf = known_faces(n)
    X = tuple(range(n))
    facetmasks = {f["mask"] for f in r["facets"]}
    nbm = Counter(); nbm_facet = Counter()
    for m, (typ, (a, A, B)) in kf.items():
        pass
    # direct enumeration of BM zero sets
    for k in range(1, n + 1):
        for A in itertools.combinations(X, k):
            for a in A:
                mask = 0
                for i, o in enumerate(orders(n)):
                    rank = {x: j for j, x in enumerate(o)}
                    ev = all(rank[a] <= rank[x] for x in A) and all(rank[x] < rank[a] for x in X if x not in A)
                    if not ev:
                        mask |= 1 << i
                nbm[k] += 1
                nbm_facet[k] += mask in facetmasks
    row = dict(n=n, dim=r["dim"], dim_expected=r["dim_expected"], vertices=r["n_vert"],
               facets=r["n_facets"], types=dict(types),
               all_facets_are_BM=all(f["type"] in ("BM", "T") for f in r["facets"]),
               BM_polys_by_sizeA=dict(nbm), BM_polys_that_are_facets_by_sizeA=dict(nbm_facet),
               rank_bad=rank_check(r, n), sec=round(el, 3))
    out["full"].append(row)
    print(row)

json.dump(out, open("out_verify_%d.json" % maxn, "w"), indent=1, ensure_ascii=False)
