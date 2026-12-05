"""Cross-check of PPL facet counts with floating-point qhull (scipy). Synthetic computation only.
All n=4 families with dimension <= maxdim (argument, default 9), plus binary n=3,4,5.
"""
import sys, itertools, json, time
import numpy as np
from scipy.spatial import ConvexHull
from rum import *

maxdim = int(sys.argv[1]) if len(sys.argv) > 1 else 9


def qhull_facets(D, n):
    D = sorted(D, key=lambda A: (len(A), A))
    V = np.array(sorted(set(vertex(o, D) for o in orders(n))), dtype=float)
    keep, pos = [], 0
    for A in D:           # drop the last coordinate of each block -> full-dimensional
        keep += list(range(pos, pos + len(A) - 1))
        pos += len(A)
    W = V[:, keep]
    if W.shape[1] == 1:
        return 2
    h = ConvexHull(W)
    eq = np.round(h.equations / np.abs(h.equations).max(axis=1, keepdims=True), 6)
    return len({tuple(r) for r in eq})


res = []
for n in (3, 4, 5):
    D = list(itertools.combinations(range(n), 2))
    a, b = hrep(D, n)["n_facets"], qhull_facets(D, n)
    res.append(("binary n=%d" % n, a, b))
    print(res[-1])
d = json.load(open("out_enum_n4.json"))
S = subsets_ge2(4)
ok = bad = skipped = 0
for r in d["rows"]:
    if r["dim"] > maxdim:
        skipped += 1
        continue
    D = [S[i] for i in range(len(S)) if r["mask"] >> i & 1]
    q = qhull_facets(D, 4)
    if q == r["facets"]:
        ok += 1
    else:
        bad += 1
        print("MISMATCH", r["family"], r["facets"], q)
print("n=4 families: agree=%d disagree=%d skipped(dim>%d)=%d" % (ok, bad, maxdim, skipped))
json.dump(dict(binary=res, n4_agree=ok, n4_disagree=bad, n4_skipped=skipped, maxdim=maxdim),
          open("out_qhull_check.json", "w"), indent=1)
