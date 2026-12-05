import re, sys, gzip, math
def run(path, n):
    op = gzip.open if path.endswith('.gz') else open
    rows = []
    with op(path, 'rt', errors='ignore') as f:
        for line in f:
            if '<=' in line:
                l, r = re.sub(r'\(\s*\d+\)', '', line).split('<=')
                v = [int(x) for x in l.split()]
                if len(v) == n*(n-1): rows.append(v)
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    nf = math.factorial(n); total = 0; sizes = {}
    for v in rows:
        A = [[0]*n for _ in range(n)]
        for (i, j), a in zip(pairs, v): A[i][j] = a
        C = [[A[i][j]-A[j][i] for j in range(n)] for i in range(n)]
        def count(img, used):
            k = len(img)
            if k == n: return 1
            c = 0
            for t in range(n):
                if not used[t] and all(C[i][k] == C[img[i]][t] for i in range(k)):
                    used[t] = True; img.append(t)
                    c += count(img, used)
                    img.pop(); used[t] = False
            return c
        stab = count([], [False]*n)
        assert nf % stab == 0
        total += nf // stab; sizes[nf // stab] = sizes.get(nf // stab, 0) + 1
    print(path, 'classes', len(rows), 'total facets', total)
    print(' orbit-size histogram', sorted(sizes.items()))
run(sys.argv[1], int(sys.argv[2]))
