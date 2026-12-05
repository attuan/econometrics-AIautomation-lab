"""SMAPO の類代表リストが、回転写像と反転で閉じているかを点検する。
C は歪対称行列（c_ij = a_ij - a_ji）。回転 r: C'_ir = -(i 行の和), C'_ri = +(i 行の和), 他は不変。"""
import re, sys, gzip, math
from math import gcd
from functools import reduce
def load(path, n):
    op = gzip.open if path.endswith('.gz') else open
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    out = []
    with op(path, 'rt', errors='ignore') as f:
        for line in f:
            if '<=' in line:
                l, _ = re.sub(r'\(\s*\d+\)', '', line).split('<=')
                v = [int(x) for x in l.split()]
                if len(v) != n*(n-1): continue
                A = [[0]*n for _ in range(n)]
                for (i, j), a in zip(pairs, v): A[i][j] = a
                out.append(norm([[A[i][j]-A[j][i] for j in range(n)] for i in range(n)]))
    return out
def norm(C):
    g = reduce(gcd, (abs(x) for row in C for x in row), 0)
    return tuple(tuple(x//g for x in row) for row in C)
def inv(C):
    return tuple(sorted(tuple(sorted(r)) for r in C))
def iso_count(C, D, first=False):
    n = len(C); used = [False]*n; img = []
    def rec():
        k = len(img)
        if k == n: return 1
        c = 0
        for t in range(n):
            if not used[t] and all(C[i][k] == D[img[i]][t] for i in range(k)):
                used[t] = True; img.append(t)
                c += rec()
                img.pop(); used[t] = False
                if first and c: return c
        return c
    return rec()
def rot(C, r):
    n = len(C); s = [sum(row) for row in C]
    D = [list(row) for row in C]
    for i in range(n):
        if i != r: D[i][r] = -s[i]; D[r][i] = s[i]
    return norm(D)
def neg(C): return tuple(tuple(-x for x in row) for row in C)
def main(path, n):
    R = load(path, n); nf = math.factorial(n)
    buckets = {}
    for idx, C in enumerate(R): buckets.setdefault(inv(C), []).append(idx)
    def find(D):
        for idx in buckets.get(inv(D), []):
            if iso_count(R[idx], D, first=True): return idx
        return None
    dup = sum(1 for idx, C in enumerate(R) if find(C) != idx)
    size = [nf // iso_count(C, C) for C in R]
    parent = list(range(len(R)))
    def root(a):
        while parent[a] != a: parent[a] = parent[parent[a]]; a = parent[a]
        return a
    missing = {}; nmiss = 0
    for idx, C in enumerate(R):
        for D in [neg(C)] + [rot(C, r) for r in range(n)]:
            j = find(D)
            if j is None:
                nmiss += 1
                key = inv(D)
                lst = missing.setdefault(key, [])
                if not any(iso_count(E, D, first=True) for E in lst): lst.append(D)
            else:
                parent[root(idx)] = root(j)
    newc = [D for l in missing.values() for D in l]
    print(path, 'n =', n)
    print(' classes in file:', len(R), ' duplicates under S_n:', dup)
    print(' total facets (sum of S_n orbit sizes):', sum(size))
    print(' classes under S_n + rotation + reversal (within file):', len({root(i) for i in range(len(R))}))
    print(' images under rotation/reversal NOT in file:', nmiss, ' distinct new S_n classes:', len(newc))
    if newc:
        print(' facets in those new classes:', sum(nf // iso_count(D, D) for D in newc))
if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]))
