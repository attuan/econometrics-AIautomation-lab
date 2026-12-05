"""P15 probe: RUM polytope restricted to a family D of choice sets.
Synthetic combinatorial computation only (no real data).
Exact arithmetic via PPL (pplpy). Alternatives are 0..n-1; a subset is a sorted tuple.
"""
import itertools, math, time
from functools import lru_cache
from ppl import (Variable, Generator_System, C_Polyhedron, point,
                 Linear_Expression)

LET = "abcdef"


def subsets_ge2(n):
    out = []
    for k in range(2, n + 1):
        out += list(itertools.combinations(range(n), k))
    return out


def sname(A):
    return "".join(LET[i] for i in A)


@lru_cache(None)
def orders(n):
    return list(itertools.permutations(range(n)))  # order[0] is the best


def coords(D):
    return [(a, A) for A in D for a in A]


def vertex(order, D):
    rank = {x: i for i, x in enumerate(order)}
    v = []
    for A in D:
        top = min(A, key=rank.__getitem__)
        v += [1 if a == top else 0 for a in A]
    return tuple(v)


@lru_cache(None)
def known_faces(n):
    """tight-set bitmask (over orders(n)) -> label, for the events
    E(a,A,B) = {a is the top of A and every element of B\\A is above a}, a in A subseteq B.
    The inequality P(E) >= 0 is: trivial p(a,A)>=0 if A==B; the Block-Marschak
    polynomial K(a,A)>=0 if B==X; a BM polynomial of the sub-universe B otherwise."""
    X = tuple(range(n))
    res = {}
    allB = [B for k in range(2, n + 1) for B in itertools.combinations(X, k)]
    ords = orders(n)
    items = []
    for B in allB:
        for k in range(1, len(B) + 1):
            for A in itertools.combinations(B, k):
                for a in A:
                    if A == B:
                        typ = "T"
                    elif B == X:
                        typ = "BM"
                    else:
                        typ = "IBM"
                    mask = 0
                    for i, o in enumerate(ords):
                        rank = {x: j for j, x in enumerate(o)}
                        ev = all(rank[a] <= rank[x] for x in A) and all(
                            rank[x] < rank[a] for x in B if x not in A)
                        if not ev:
                            mask |= 1 << i
                    items.append((typ, mask, (a, A, B)))
                    if len(B) - len(A) >= 2 and len(A) >= 2:
                        # regularity p(a,A) >= p(a,B) across non-adjacent sets
                        mask = 0
                        for i, o in enumerate(ords):
                            rank = {x: j for j, x in enumerate(o)}
                            ev = all(rank[a] <= rank[x] for x in A) and not all(
                                rank[a] <= rank[x] for x in B)
                            if not ev:
                                mask |= 1 << i
                        items.append(("REG", mask, (a, A, B)))
    prio = {"REG": -1, "IBM": 0, "BM": 1, "T": 2}
    for typ, mask, lab in sorted(items, key=lambda t: prio[t[0]]):
        res[mask] = (typ, lab)   # higher priority overwrites
    return res


def hrep(D, n):
    """Return dict with dimension, equalities, facets (normalised), using PPL."""
    D = sorted(D, key=lambda A: (len(A), A))
    cs = coords(D)
    d = len(cs)
    ords = orders(n)
    vecs = [vertex(o, D) for o in ords]
    uniq = sorted(set(vecs))
    gs = Generator_System()
    for v in uniq:
        gs.insert(point(Linear_Expression(list(v), 0)))
    t0 = time.perf_counter()
    P = C_Polyhedron(gs)
    cons = P.minimized_constraints()
    dim = P.affine_dimension()
    t1 = time.perf_counter()
    blocks, pos = [], 0
    for A in D:
        blocks.append((pos, pos + len(A)))
        pos += len(A)
    kf = known_faces(n)
    neq, facets = 0, []
    for c in cons:
        if c.is_equality():
            neq += 1
            continue
        co = [int(x) for x in c.coefficients()]
        co += [0] * (d - len(co))
        b = int(c.inhomogeneous_term())
        # tight set over all n! orders
        mask = 0
        for i, v in enumerate(vecs):
            s = b + sum(ci * vi for ci, vi in zip(co, v))
            assert s >= 0
            if s == 0:
                mask |= 1 << i
        # normal form: each block has min coefficient 0; sum c p >= r
        for lo, hi in blocks:
            m = min(co[lo:hi])
            for j in range(lo, hi):
                co[j] -= m
            b += m
        g = 0
        for x in co + [b]:
            g = math.gcd(g, abs(x))
        g = g or 1
        co = [x // g for x in co]
        r = -b // g
        terms = tuple(sorted(((cs[j][1], cs[j][0]), co[j]) for j in range(d) if co[j]))
        typ, lab = kf.get(mask, ("O", None))
        facets.append(dict(type=typ, label=lab, terms=terms, rhs=r, mask=mask))
    return dict(D=D, dim=dim, n_eq=neq, n_vert=len(uniq), n_facets=len(facets),
                facets=facets, time=t1 - t0,
                dim_expected=sum(len(A) - 1 for A in D))


def canon_ineq(terms, rhs, n):
    best = None
    for g in itertools.permutations(range(n)):
        t = tuple(sorted(((len(A), tuple(sorted(g[x] for x in A)), g[a]), c)
                         for (A, a), c in terms))
        key = (rhs, len(t), t)
        if best is None or key < best:
            best = key
    return best


def show_canon(key):
    rhs, _, t = key
    s = " + ".join(("" if c == 1 else str(c) + "*") + "p(%s|%s)" % (LET[a], sname(A))
                   for (_, A, a), c in t)
    return "%s >= %d" % (s, rhs)


def show_ineq(terms, rhs):
    s = " + ".join(("" if c == 1 else str(c) + "*") + "p(%s|%s)" % (LET[a], sname(A))
                   for (A, a), c in terms)
    return "%s >= %d" % (s, rhs)


def bm_cover_count(mask, n):
    """number of facet-defining BM faces (2<=|A|<=n-1, B=X) containing the tight set."""
    X = tuple(range(n))
    k = 0
    for m, (typ, (a, A, B)) in _bm_all(n):
        if mask & ~m == 0:
            k += 1
    return k


@lru_cache(None)
def _bm_all(n):
    X = tuple(range(n))
    ords = orders(n)
    out = []
    for k in range(2, n):
        for A in itertools.combinations(X, k):
            for a in A:
                mask = 0
                for i, o in enumerate(ords):
                    rank = {x: j for j, x in enumerate(o)}
                    ev = all(rank[a] <= rank[x] for x in A) and all(
                        rank[x] < rank[a] for x in X if x not in A)
                    if not ev:
                        mask |= 1 << i
                out.append((mask, ("BM", (a, A, X))))
    return out
