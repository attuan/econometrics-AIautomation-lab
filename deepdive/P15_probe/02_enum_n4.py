"""Step 4: all families of choice sets on n=4 up to relabelling. Synthetic computation only.
Policy: the empty family is excluded. Families that do not cover all 4 alternatives are computed
too but flagged (covers=False); they are RUM polytopes of a smaller universe.
usage: python 02_enum_n4.py [n]   (n=3 or 4)
"""
import sys, itertools, json, time
from collections import Counter, defaultdict
from rum import *

n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
S = subsets_ge2(n)
idx = {A: i for i, A in enumerate(S)}
perms = list(itertools.permutations(range(n)))
ptab = [[idx[tuple(sorted(g[x] for x in A))] for A in S] for g in perms]


def canon_mask(m):
    best = None
    for t in ptab:
        mm = 0
        for i in range(len(S)):
            if m >> i & 1:
                mm |= 1 << t[i]
        if best is None or mm < best:
            best = mm
    return best


def connected(D):
    comp = []
    for A in D:
        A = set(A)
        new = [A]
        for c in comp:
            if c & A:
                new[0] |= c
            else:
                new.append(c)
        comp = new
    return len(comp) == 1


orbits = defaultdict(int)
for m in range(1, 1 << len(S)):
    orbits[canon_mask(m)] += 1
print("n=%d subsets=%d families(nonempty)=%d orbits=%d" % (n, len(S), (1 << len(S)) - 1, len(orbits)))

rows = []
other_classes = defaultdict(list)   # canonical inequality -> list of family ids
ibm_classes = defaultdict(list)
t0 = time.perf_counter()
for fid, (m, size) in enumerate(sorted(orbits.items(), key=lambda kv: (bin(kv[0]).count("1"), kv[0]))):
    D = [S[i] for i in range(len(S)) if m >> i & 1]
    r = hrep(D, n)
    assert r["dim"] == r["dim_expected"] and r["n_eq"] == len(D)
    types = Counter(f["type"] for f in r["facets"])
    covers = len(set().union(*map(set, D))) == n
    oc = Counter()
    for f in r["facets"]:
        if f["type"] in ("O", "IBM", "REG"):
            key = canon_ineq(f["terms"], f["rhs"], n)
            oc[(f["type"], key)] += 1
    for (typ, key), cnt in oc.items():
        if typ == "O":
            other_classes[key].append((fid, cnt))
        else:
            ibm_classes[(typ,) + key].append((fid, cnt))
    rows.append(dict(id=fid, mask=m, family=" ".join(sname(A) for A in r["D"]), k=len(D),
                     orbit_size=size, covers=covers, connected=connected(D), dim=r["dim"],
                     vertices=r["n_vert"], facets=r["n_facets"], T=types["T"], BM=types["BM"],
                     IBM=types["IBM"], REG=types["REG"], O=types["O"],
                     other=[(show_canon(key), cnt, bm_cover_count(
                         next(f["mask"] for f in r["facets"] if f["type"] == "O" and canon_ineq(f["terms"], f["rhs"], n) == key), n))
                         for (typ, key), cnt in oc.items() if typ == "O"],
                     sec=r["time"]))
el = time.perf_counter() - t0
print("computed %d families in %.2fs" % (len(rows), el))


def tally(sel, name):
    R = [r for r in rows if sel(r)]
    a = sum(1 for r in R if r["IBM"] == 0 and r["O"] == 0 and r["REG"] == 0)
    b = sum(1 for r in R if r["IBM"] > 0 and r["O"] == 0 and r["REG"] == 0)
    b2 = sum(1 for r in R if r["REG"] > 0 and r["O"] == 0)
    c = sum(1 for r in R if r["O"] > 0)
    print("%-28s orbits=%4d | T/BM only=%4d | +IBM only=%4d | +REG (no other)=%4d | has other=%4d | max facets=%d"
          % (name, len(R), a, b, b2, c, max(r["facets"] for r in R)))
    return dict(name=name, orbits=len(R), T_BM_only=a, IBM_no_other=b, REG_no_other=b2, has_other=c,
                max_facets=max(r["facets"] for r in R),
                labelled=sum(r["orbit_size"] for r in R))


tl = [tally(lambda r: True, "all nonempty"),
      tally(lambda r: r["covers"], "covers X"),
      tally(lambda r: r["covers"] and r["connected"], "covers X and connected"),
      tally(lambda r: not r["covers"], "does not cover X")]
print("\ndistinct classes of type-(iii) inequalities (up to relabelling):", len(other_classes))
oc_out = []
for key, fams in sorted(other_classes.items(), key=lambda kv: kv[0]):
    fams_cov = [f for f, _ in fams if rows[f]["covers"]]
    ex = min(fams, key=lambda fc: rows[fc[0]]["k"])[0]
    print("  %-90s in %3d families (%3d covering); smallest: [%s]" % (show_canon(key), len(fams), len(fams_cov), rows[ex]["family"]))
    oc_out.append(dict(ineq=show_canon(key), n_families=len(fams), n_covering=len(fams_cov),
                       smallest_family=rows[ex]["family"], n_terms=key[1], rhs=key[0],
                       max_coef=max(c for _, c in key[2])))
print("\ndistinct classes of IBM inequalities:", len(ibm_classes))
ibm_out = []
for key, fams in sorted(ibm_classes.items(), key=lambda kv: kv[0]):
    print("  %-4s %-70s in %3d families" % (key[0], show_canon(key[1:]), len(fams)))
    ibm_out.append(dict(type=key[0], ineq=show_canon(key[1:]), n_families=len(fams)))
print("\nby k (covering families): k, orbits, with other, max facets")
byk = []
for k in range(1, len(S) + 1):
    R = [r for r in rows if r["k"] == k and r["covers"]]
    if R:
        byk.append(dict(k=k, orbits=len(R), has_other=sum(r["O"] > 0 for r in R),
                        T_BM_only=sum(r["O"] == 0 and r["IBM"] == 0 and r["REG"] == 0 for r in R),
                        no_other=sum(r["O"] == 0 for r in R),
                        min_facets=min(r["facets"] for r in R), max_facets=max(r["facets"] for r in R)))
        print(byk[-1])
json.dump(dict(n=n, rows=rows, tally=tl, other_classes=oc_out, ibm_classes=ibm_out, byk=byk, seconds=el),
          open("out_enum_n%d.json" % n, "w"), indent=1, ensure_ascii=False)
import csv
with open("out_enum_n%d.csv" % n, "w", newline="") as fh:
    w = csv.writer(fh)
    cols = ["id", "family", "k", "orbit_size", "covers", "connected", "dim", "vertices", "facets", "T", "BM", "IBM", "REG", "O"]
    w.writerow(cols + ["other_inequalities"])
    for r in rows:
        w.writerow([r[c] for c in cols] + [" ; ".join("%s (x%d)" % (s, c) for s, c, _ in r["other"])])
