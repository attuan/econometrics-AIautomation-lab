import re, sys, gzip, math, itertools
sys.setrecursionlimit(10000)
import closure as cl
n = 8; nf = math.factorial(n)
path = sys.argv[1]
pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
raw = []
for line in gzip.open(path, 'rt', errors='ignore'):
    if '<=' in line:
        l, r = line.split('<=')
        v = [int(x) for x in l.split()]
        A = [[0]*n for _ in range(n)]
        for (i, j), a in zip(pairs, v): A[i][j] = a
        raw.append((A, int(r)))
def raw_stab(A):
    used = [False]*n; img = []
    def rec():
        k = len(img)
        if k == n: return 1
        c = 0
        for t in range(n):
            if not used[t] and all(A[i][k] == A[img[i]][t] and A[k][i] == A[t][img[i]] for i in range(k)):
                used[t] = True; img.append(t); c += rec(); img.pop(); used[t] = False
        return c
    return rec()
print('sum of raw 56-vector orbit sizes:', sum(nf // raw_stab(A) for A, _ in raw))
R = [cl.norm([[A[i][j]-A[j][i] for j in range(n)] for i in range(n)]) for A, _ in raw]
# 重複の組
b = {}
for idx, C in enumerate(R): b.setdefault(cl.inv(C), []).append(idx)
dups = []
for lst in b.values():
    for x in range(len(lst)):
        for y in range(x):
            if cl.iso_count(R[lst[y]], R[lst[x]], first=True): dups.append((lst[y]+1, lst[x]+1))
print('duplicate pairs (1-based row numbers):', sorted(dups))
distinct = {}
for idx, C in enumerate(R):
    key = cl.inv(C)
    if not any(cl.iso_count(R[j], C, first=True) for j in distinct.get(key, [])): distinct.setdefault(key, []).append(idx)
ids = [j for l in distinct.values() for j in l]
print('distinct S_8 classes:', len(ids), ' facets:', sum(nf // cl.iso_count(R[j], R[j]) for j in ids))
for a, bb in sorted(dups)[:2]:
    print('row', a, raw[a-1][0], raw[a-1][1]); print('row', bb, raw[bb-1][0], raw[bb-1][1])
