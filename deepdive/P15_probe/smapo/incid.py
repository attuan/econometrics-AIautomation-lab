import itertools
from operator import mul
import closure as cl
n=8
up=[(i,j) for i in range(n) for j in range(i+1,n)]
def inc(p):
    pos=[0]*n
    for k,e in enumerate(p): pos[e]=k
    return tuple(1 if pos[i]<pos[j] else 0 for i,j in up)
VERT=[inc(p) for p in itertools.permutations(range(n))]
R=cl.load('../dl/lop8old.gz',n)
out=[]
for idx,C in enumerate(R):
    c=[C[i][j] for i,j in up]
    vals=[sum(map(mul,c,v)) for v in VERT]; b=max(vals)
    out.append((vals.count(b), idx+1))
out.sort(reverse=True)
print('top 40 (incidence,row):', out[:40])
print('min:', out[-1], 'median:', out[len(out)//2][0])
for lo,hi in [(28,28),(29,40),(41,60),(61,100),(101,200),(201,500),(501,1000),(1001,5000),(5001,50000)]:
    print(lo,hi,sum(1 for k,_ in out if lo<=k<=hi))
