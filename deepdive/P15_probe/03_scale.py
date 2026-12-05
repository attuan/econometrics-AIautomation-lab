"""Step 5: size estimates for n=5,6. Synthetic computation only.
(a) Burnside count of families up to relabelling; (b) timing of facet computation on sampled n=5 families.
usage: python 03_scale.py count
       python 03_scale.py one <n> <mask>          (worker: one family, prints JSON)
       python 03_scale.py sample <n_uniform> <timeout_sec> <workers>
"""
import sys, itertools, json, time, random, subprocess, math
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


def burnside(n):
    S = [A for k in range(2, n + 1) for A in itertools.combinations(range(n), k)]
    idx = {A: i for i, A in enumerate(S)}
    tot = 0
    for g in itertools.permutations(range(n)):
        img = [idx[tuple(sorted(g[x] for x in A))] for A in S]
        seen = [False] * len(S)
        c = 0
        for i in range(len(S)):
            if not seen[i]:
                c += 1
                j = i
                while not seen[j]:
                    seen[j] = True
                    j = img[j]
        tot += 2 ** c
    assert tot % math.factorial(n) == 0
    return len(S), tot // math.factorial(n)


if sys.argv[1] == "count":
    prev = 1
    res = []
    for n in range(2, 7):
        m, orb = burnside(n)
        row = dict(n=n, subsets=m, labelled_families=2 ** m, orbits_incl_empty=orb,
                   orbits_nonempty=orb - 1, orbits_covering=orb - prev,
                   naive_2m_over_nfact=2 ** m / math.factorial(n))
        prev = orb
        res.append(row)
        print(row)
    json.dump(res, open("out_count.json", "w"), indent=1)

elif sys.argv[1] == "one":
    from rum import *
    n, mask = int(sys.argv[2]), int(sys.argv[3])
    S = subsets_ge2(n)
    D = [S[i] for i in range(len(S)) if mask >> i & 1]
    t = time.perf_counter()
    r = hrep(D, n)
    el = time.perf_counter() - t
    types = Counter(f["type"] for f in r["facets"])
    oc = set()
    if types["O"] <= 3000:
        for f in r["facets"]:
            if f["type"] == "O":
                oc.add(canon_ineq(f["terms"], f["rhs"], n))
    mx = max([c for f in r["facets"] for _, c in f["terms"]] or [0])
    print(json.dumps(dict(mask=mask, k=len(D), family=" ".join(sname(A) for A in r["D"]), dim=r["dim"],
                          vertices=r["n_vert"], facets=r["n_facets"], types=dict(types),
                          other_classes=len(oc) if types["O"] <= 3000 else None, max_coef=mx,
                          max_rhs=max([f["rhs"] for f in r["facets"]] or [0]),
                          ppl_sec=r["time"], total_sec=el)))

elif sys.argv[1] == "sample":
    nu, tmo, nw = int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
    n = 5
    S = [A for k in range(2, n + 1) for A in itertools.combinations(range(n), k)]

    def fam(pred):
        return sum(1 << i for i, A in enumerate(S) if pred(A))
    special = {"binary (size 2)": fam(lambda A: len(A) == 2),
               "size 3": fam(lambda A: len(A) == 3),
               "size 4": fam(lambda A: len(A) == 4),
               "size 2,3": fam(lambda A: len(A) <= 3),
               "size 3,4": fam(lambda A: len(A) in (3, 4)),
               "size 2,4": fam(lambda A: len(A) in (2, 4)),
               "size 2,3,4 (all but X)": fam(lambda A: len(A) <= 4),
               "size 2,5": fam(lambda A: len(A) in (2, 5)),
               "size 3,4,5": fam(lambda A: len(A) >= 3),
               "all": fam(lambda A: True)}
    rng = random.Random(20261205)
    jobs = [(name, m) for name, m in special.items()]
    jobs += [("uniform", rng.getrandbits(len(S))) for _ in range(nu)]

    def run(job):
        name, m = job
        t = time.perf_counter()
        try:
            p = subprocess.run([sys.executable, __file__, "one", str(n), str(m)], capture_output=True,
                               text=True, timeout=tmo)
            d = json.loads(p.stdout)
        except subprocess.TimeoutExpired:
            d = dict(mask=m, k=bin(m).count("1"), timeout=True,
                     family=" ".join("".join("abcde"[i] for i in A) for i2, A in enumerate(S) if m >> i2 & 1))
        d["name"] = name
        d["wall"] = time.perf_counter() - t
        return d
    t0 = time.perf_counter()
    out = []
    with ThreadPoolExecutor(nw) as ex:
        for d in ex.map(run, jobs):
            out.append(d)
            print(json.dumps(d), flush=True)
    json.dump(dict(rows=out, wall=time.perf_counter() - t0, timeout=tmo, workers=nw),
              open("out_sample_n5.json", "w"), indent=1)
