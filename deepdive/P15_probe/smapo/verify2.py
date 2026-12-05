"""独立な再点検（closure.py を使わない）。56 次元の生の係数のまま、有理数で階数を計算する。"""
import gzip, itertools, sys
from fractions import Fraction
n=8
pairs=[(i,j) for i in range(n) for j in range(n) if i!=j]
rows=[l for l in gzip.open(sys.argv[1],'rt') if '<=' in l]
perms=list(itertools.permutations(range(n)))
def parse(r):
    l,rhs=rows[r-1].split('<='); v=[int(x) for x in l.split()]
    A=[[0]*n for _ in range(n)]
    for (i,j),a in zip(pairs,v): A[i][j]=a
    return A,int(rhs)
def val(A,p): return sum(A[p[a]][p[b]] for a in range(n) for b in range(a+1,n))
def rank(vecs):
    basis=[]  # list of (pivot, vec)
    for v in vecs:
        v=[Fraction(x) for x in v]
        for piv,b in basis:
            if v[piv]!=0:
                f=v[piv]; v=[x-f*y for x,y in zip(v,b)]
        piv=next((k for k,x in enumerate(v) if x!=0),None)
        if piv is not None:
            f=v[piv]; basis.append((piv,[x/f for x in v]))
            if len(basis)==28: break
    return len(basis)
def incidence(p):
    pos=[0]*n
    for k,e in enumerate(p): pos[e]=k
    return [1 if pos[i]<pos[j] else 0 for i,j in pairs]
for r in [int(x) for x in sys.argv[2].split(',')]:
    A,rhs=parse(r)
    vals=[val(A,p) for p in perms]; m=max(vals)
    viol=[p for p,v in zip(perms,vals) if v>rhs]
    tight=[p for p,v in zip(perms,vals) if v==rhs]
    print('row',r,'rhs',rhs,'max',m,'violating orders',len(viol),'tight',len(tight),'rank of tight vertices',rank([incidence(p) for p in tight]) if tight else 0, '(facet needs 28)')
    if viol: print('   example violating order (0=A..7=H):',''.join('ABCDEFGH'[e] for e in viol[0]),'value',val(A,viol[0]))
# 重複の明示的確認: 行 a を置換すると、行 b と「等式 x_ij+x_ji=1 の線形結合」だけ違う
def equiv(a,b):
    A,ra=parse(a); B,rb=parse(b)
    for p in perms:
        ok=True; shift=0
        for i in range(n):
            for j in range(i+1,n):
                d1=A[p[i]][p[j]]-B[i][j]; d2=A[p[j]][p[i]]-B[j][i]
                if d1!=d2: ok=False; break
                shift+=d1
            if not ok: break
        if ok and ra-rb==shift: return p
    return None
for a,b in [(1780,12232),(2257,12234),(2276,12233),(3584,12239),(4168,12238),(4185,12236),(4195,12235),(5084,12240)]:
    p=equiv(a,b); print('rows',a,b,'equivalent via node map' if p else 'NOT equivalent', p)
