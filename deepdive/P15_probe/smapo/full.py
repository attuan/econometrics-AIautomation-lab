import sys, math
import closure as cl
def closure_of(R, n, use_neg):
    nf = math.factorial(n)
    classes = {}   # inv -> list of reps
    order = []
    def add(D):
        key = cl.inv(D)
        lst = classes.setdefault(key, [])
        for E in lst:
            if cl.iso_count(E, D, first=True): return False
        lst.append(D); order.append(D); return True
    ninput = sum(add(C) for C in R)
    k = 0
    while k < len(order):
        C = order[k]; k += 1
        imgs = [cl.rot(C, r) for r in range(n)] + ([cl.neg(C)] if use_neg else [])
        for D in imgs: add(D)
    tot = sum(nf // cl.iso_count(D, D) for D in order)
    return ninput, len(order), tot
for path in sys.argv[2:]:
    n = int(sys.argv[1]); R = cl.load(path, n)
    for use_neg in (False, True):
        a, b, t = closure_of(R, n, use_neg)
        print(path, 'rows', len(R), 'distinct S_n classes in file', a, '| closure under rotation' + (' + reversal' if use_neg else ''), ': S_n classes', b, 'facets', t)
