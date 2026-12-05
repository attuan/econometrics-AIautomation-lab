"""SMAPO の 1997 年版リスト（lop8.gz）が、単体的ファセットの隣接について閉じているかの標本点検。
単体的ファセット（接する頂点がちょうど 28 個）を無作為に選び、28 本のリッジごとに隣のファセットを
厳密な有理数計算で求め、S_8 の同値を除いてリストにあるかを調べる。乱数の種は固定。"""
import sys, itertools, random, math
from fractions import Fraction
from operator import mul
import closure as cl
n = 8; N = int(sys.argv[2]); random.seed(20261205)
up = [(i, j) for i in range(n) for j in range(i+1, n)]
perms = list(itertools.permutations(range(n)))
def inc(p):
    pos = [0]*n
    for k, e in enumerate(p): pos[e] = k
    return tuple(1 if pos[i] < pos[j] else 0 for i, j in up)
VERT = [inc(p) for p in perms]
R = cl.load(sys.argv[1], n)
buckets = {}
for idx, C in enumerate(R): buckets.setdefault(cl.inv(C), []).append(idx)
def find(D):
    for idx in buckets.get(cl.inv(D), []):
        if cl.iso_count(R[idx], D, first=True): return idx
    return None
def dot(a, b): return sum(map(mul, a, b))
def tomat(d):
    D = [[0]*n for _ in range(n)]
    for (i, j), x in zip(up, d): D[i][j] = x; D[j][i] = -x
    return D
order = list(range(len(R))); random.shuffle(order)
done = 0; nridge = 0; missing = []; hist = {}
for idx in order:
    if done >= N: break
    c = [R[idx][i][j] for i, j in up]
    vals = [dot(c, v) for v in VERT]; b = max(vals)
    V = [v for v, x in zip(VERT, vals) if x == b]
    if len(V) != 28: continue
    # (g, gamma) を解く: g.v - gamma = [v == u]。28 式 29 未知数。右辺を単位行列にして掃き出す
    M = [[Fraction(x) for x in v] + [Fraction(-1)] + [Fraction(int(k == r)) for k in range(28)] for r, v in enumerate(V)]
    piv = []
    row = 0
    for col in range(29):
        pr = next((r for r in range(row, 28) if M[r][col] != 0), None)
        if pr is None: continue
        M[row], M[pr] = M[pr], M[row]
        f = M[row][col]; M[row] = [x/f for x in M[row]]
        for r in range(28):
            if r != row and M[r][col] != 0:
                f = M[r][col]; M[r] = [x - f*y for x, y in zip(M[r], M[row])]
        piv.append(col); row += 1
        if row == 28: break
    assert row == 28
    for k in range(28):           # V[k] を外す
        sol = [Fraction(0)]*29
        for r, col in enumerate(piv): sol[col] = M[r][29+k]
        den = math.lcm(*[x.denominator for x in sol])
        g = [int(x*den) for x in sol[:28]]; gamma = int(sol[28]*den)
        best = None
        for v, x in zip(VERT, vals):
            t = dot(g, v) - gamma
            if t < 0:
                lam = Fraction(b - x, -t)
                if best is None or lam < best: best = lam
        assert best is not None and best > 0
        d = [best.denominator*ci + best.numerator*gi for ci, gi in zip(c, g)]
        D = cl.norm(tomat(d))
        j = find(D); nridge += 1
        if j is None: missing.append((idx+1, k, D))
        else: hist[j] = hist.get(j, 0) + 1
    done += 1
    if done % 10 == 0: print('facets', done, 'ridges', nridge, 'neighbours not in list', len(missing), flush=True)
print('DONE simplicial facets sampled', done, 'ridges', nridge, 'distinct neighbour classes', len(hist), 'neighbours NOT in list', len(missing))
for m in missing[:20]: print(' missing: from row', m[0], 'ridge', m[1], m[2])
