"""Geometry compiled from AYA studies 01–15. Internal addresses start at zero."""
from collections import Counter, deque
from itertools import combinations, permutations
from pathlib import Path
from functools import lru_cache
import json
from math import sqrt
from lens import family, CUBE

D = json.loads(Path(__file__).with_suffix('.json').read_text())
CUBES = list(map(set,D['cubes']))
F,R = D['reflections'],D['rotation']
A,B = [0,1,3,7,6,4],[8,9,16,17,18,13]
MAP = [[B.index(f[i]) for i in A] for f in F]
CYCLES = list(D['cycles'].values())
MOD = 65521
L = (sqrt(5)-1)/2


def xyz(row):
    vals = dict(zip('0 1 lambda varphi lambda^2 2lambda'.split(),[0,1,L,1+L,L*L,2*L]))
    return tuple((-1 if v.startswith('-') else 1)*vals[v.lstrip('-')] for v in row)


X = list(map(xyz,D['coord']))
G = [set() for _ in range(62*10)]
for layer in range(9):
    for a,b in D['links']:
        i,j = a+62*layer,b+62*layer
        G[i].add(j)
        G[j].add(i)


@lru_cache(None)
def distances(i):
    d = {i:0}
    q = deque([i])
    while q:
        u = q.popleft()
        for v in G[u]:
            if v not in d:
                d[v] = d[u]+1
                q.append(v)
    return d


def dist(i,j,level=3):
    return distances(i+62*level)[j+62*level]


def nb(i,group):
    return [j for j in group if j+186 in G[i+186]]


V,W,J = range(20),range(20,32),range(32,62)
RULES = [(i,nb(i,W),L) for i in [*J,*V]]+[(i,nb(i,V),L*L) for i in J]


def reconstruct(anchors):
    known = dict(anchors)
    for _ in range(62):
        size = len(known)
        for i,ids,k in RULES:
            terms = {i:1,**{j:-k for j in ids}}
            missing = terms.keys()-known.keys()
            if len(missing)==1:
                z = next(iter(missing))
                known[z] = tuple(-sum(c*known[j][h] for j,c in terms.items()
                                     if j!=z)/terms[z] for h in range(3))
        if len(known)==size:
            break
    return known


ROUTES = []
for w in W:
    paths = [(w,)]
    for j in nb(w,J):
        paths.append((j,next(u for u in nb(j,W) if u!=w)))
    for v in nb(w,V):
        paths.append((v,next(j for j in nb(v,J) if w not in nb(j,W))))
    ROUTES.append(paths)


def encode(values):
    if len(values)!=12 or any(type(x)!=int or not 0<=x<MOD for x in values):
        raise ValueError('12 field elements required')
    y = [0]*62
    y[20:32] = values
    for i,ids,_ in RULES[:50]:
        y[i] = sum(y[j] for j in ids)%MOD
    return y


def decode(y,correct=True,cycles=True):
    if len(y)!=62 or any(type(x)!=int or not -1<=x<MOD for x in y):
        raise ValueError('invalid layer')
    if not correct:
        return tuple(y[20:32]) if -1 not in y[20:32] else None
    out = []
    for paths in ROUTES:
        votes = Counter((y[p[0]]-(y[p[1]] if len(p)>1 else 0))%MOD
                        for p in paths if all(y[i]>=0 for i in p))
        if not votes:
            return None
        val,n = votes.most_common(1)[0]
        if 2*n<=sum(votes.values()):
            return None
        out.append(val)
    errors = {i for i,(v,u) in enumerate(zip(y,encode(out))) if v!=-1 and v!=u}
    if 2*len(errors)+y.count(-1)>10 and not (
            cycles and -1 not in y and any(errors<=set(c) for c in [*CYCLES,V])):
        return None
    return tuple(out)


def edges(ids):
    return {tuple(sorted((i,j))) for i,j in combinations(range(8),2)
            if abs(sum((x-y)**2 for x,y in zip(X[ids[i]],X[ids[j]]))-4)<1e-8}


EA,EB = edges(A+[2,5]),edges(B+[2,5])
ISOS = [list(p[:6]) for seq in permutations(range(6)) for p in [seq+(6,7)]
        if {tuple(sorted((p[i],p[j]))) for i,j in EA}==EB]


def markers(f,k):
    a = [int((i-k)%6 in (0,3)) for i in range(6)]
    return a,[a[i] for i in MAP[f]],k%2


def infer(a,b,pole):
    return [(f,k) for f in range(3) for k in range(6)
            if (pole is None or pole==k%2)
            and all(x is None or x==y for x,y in zip(a+b,sum(markers(f,k)[:2],[])))]


def review(f,disputes,off):
    # One comparison per reviewer. Pick the best of the two valid partitions.
    # Validate the two K3,3 components by their incidence, then group the requests.
    groups = {i:frozenset(m[i] for m in MAP) for i in range(6)}
    if len(set(groups.values()))!=2 or any(len(g)!=3 for g in groups.values()):
        raise ValueError("invalid bilateral core")
    disputes = {i for i in disputes if MAP[f][i] in groups[i]}
    fixed = [i for i in V if F[f][i]==i]
    observer = next(c for c in CUBES if {F[f][i] for i in c}==c)
    plans = []
    for pair in ([fixed[:2]] if 3 in off else [fixed[:2],fixed[2:]]):
        plans.append([next((j for j in sorted(disputes) if
                          max(dist(A[j],u),dist(F[f][A[j]],u))<=2),None) for u in pair])
    served = max(({x for x in plan if x is not None} for plan in plans),key=len)
    ready = [v for v in sorted(observer) if max(dist(u,v) for u in fixed)<=4]
    return served if 4 not in off and ready else set(),ready


def audit():
    known = reconstruct({i:X[i] for i in (20,21,22)})
    assert len(known)==62 and max(abs(u-v) for i in known for u,v in zip(known[i],X[i]))<1e-8
    assert len(ISOS)==6 and all(m in ISOS for m in MAP)
    assert all(len(u&v)==2 for u,v in combinations(CUBES,2))
    assert all(len({m[i] for m in MAP})==3 and all(m[i]%2==i%2 for m in MAP) for i in range(6))
    assert all(len(review(f,set(range(6)),set())[1])==8 for f in range(3))
    assert all(len(c)==len(set(c))==12 and all(dist(i,j)==1 for i,j in zip(c,c[1:]+c[:1])) for c in CYCLES)
    assert all(len(r)==11 and len(set(sum(r,())))==21 for r in ROUTES)
    assert all(infer(*markers(f,k))==[(f,k)] for f in range(3) for k in range(6))
    assert all(len(family(CUBE-{e}))==1 for e in CUBE)
    assert sum(len(family(CUBE-set(e)))==1 for e in combinations(CUBE,2))==63
    return dict(points=len(known),cycles=len(CYCLES),maps=len(ISOS),states=18)


@lru_cache(None)
def completions(observed):
    # Enumerate labelled graphs with fixed poles, independently of the pair mapping.
    return {g for g in GRAPHS if observed<=g}


def relabel(graph,p):
    return frozenset(tuple(sorted((p[i],p[j]))) for i,j in graph)


GRAPHS = {relabel(EA,list(q)+[6,7]) for q in permutations(range(6))}


def repair(raw,permutation,local_edges):
    # The address calibration is supplied separately from the damaged topology.
    # The physical map is accepted only if local completion is unique.
    options=completions(frozenset(local_edges))
    if len(options)!=1:
        return [None]*12
    if relabel(EB,permutation+[6,7]) not in options:
        return [None]*12
    return [raw[2*i+h] for i in permutation for h in range(2)]
