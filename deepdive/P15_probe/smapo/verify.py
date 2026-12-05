"""行が LOP(8) の妥当不等式か・ファセットかを、8! 個の頂点の総当たりで直接確かめる。"""
import sys, gzip, itertools, random
import closure as cl
n = 8; P = 1000003
perms = list(itertools.permutations(range(n)))
up = [(i, j) for i in range(n) for j in range(i+1, n)]
def facet_check(C):
    # 目的関数: sum_{i before j} C[i][j] (i<j の座標だけで書いた歪対称表現。定数差は無視)
    best = None; tight = []
    for p in perms:
        v = 0
        for a in range(n):
            pa = p[a]; row = C[pa]
            for b in range(a+1, n):
                pb = p[b]
                if pa < pb: v += row[pb]
        if best is None or v > best: best, tight = v, [p]
        elif v == best: tight.append(p)
    basis = {}
    for p in tight:
        pos = [0]*n
        for k, e in enumerate(p): pos[e] = k
        vec = [1 if pos[i] < pos[j] else 0 for i, j in up] + [1]
        for col in range(len(vec)):
            if vec[col] % P == 0: continue
            if col in basis:
                f = vec[col]; bv = basis[col]
                vec = [(x - f*y) % P for x, y in zip(vec, bv)]
            else:
                invp = pow(vec[col], P-2, P)
                basis[col] = [(x*invp) % P for x in vec]; break
        if len(basis) == 28: break
    return best, len(tight), len(basis)
R = cl.load(sys.argv[1], n)
rows = [int(x) for x in sys.argv[2].split(',')]
for r in rows:
    C = R[r-1]
    print('row', r, 'max, #tight vertices(until rank 28 reached: lower bound), rank:', facet_check(C))
    if len(sys.argv) > 3:
        for D in [cl.rot(C, k) for k in range(n)] + [cl.neg(C)]:
            print('   image:', facet_check(D))
