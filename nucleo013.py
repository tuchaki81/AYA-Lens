"""Geometry of AYA Célula 05. Vertex numbers here are zero-based."""
from collections import deque, Counter
from functools import lru_cache
from itertools import combinations
from math import dist, isclose
from heapq import heappush, heappop

from geometry003 import CUBES, D, X, L, J, W

RINGS = D['cycles']
CUBES5 = dict(zip('ABCDE', CUBES))
POLES = {a+b: sorted(CUBES5[a] & CUBES5[b]) for a,b in RINGS}
BRIDGES = {a+b: sorted(set(RINGS[a]) & set(RINGS[b]))
           for a,b in combinations(sorted(RINGS),2) if set(a).isdisjoint(b)}
LEVEL = 18


def build(last):
    coords = [tuple(x*L**s for x in v) for s in range(last+1) for v in X]
    graph = [{} for _ in coords]
    for s in range(last):
        for i,j in D['links']:
            u,v = i+62*s,j+62*s
            graph[u][v] = graph[v][u] = dist(coords[u],coords[v])
    return graph


G = build(LEVEL)


def bfs(start, ring=None):
    allowed = set(RINGS[ring]) if ring else None
    queue = deque([start])
    hops = {start:0}
    while queue:
        u = queue.popleft()
        for v in G[u]:
            if v not in hops and (allowed is None or v%62 in allowed):
                hops[v] = hops[u]+1
                queue.append(v)
    return hops


def dijkstra(start, graph=G):
    queue = [(0,start)]
    costs = {start:0}
    while queue:
        d,u = heappop(queue)
        if d > costs[u]:
            continue
        for v,w in graph[u].items():
            if d+w < costs.get(v,float('inf')):
                costs[v] = d+w
                heappush(queue,(d+w,v))
    return costs


@lru_cache(None)
def metric(pole,s):
    return dijkstra(62*s+pole)


@lru_cache(None)
def receivers(key,s):
    """All 62 candidates compete on the worst weighted route from four poles."""
    sources = POLES[key[:2]]+POLES[key[2:]]
    worst = [max(metric(p,s)[62*s+i] for p in sources)/L**s for i in range(62)]
    return [i for i,x in enumerate(worst) if isclose(x,min(worst),abs_tol=1e-9)]


def sign(axis,w):
    return 1 if sum(x*y for x,y in zip(X[POLES[axis][0]],X[w]))>0 else -1


def step(axis,j,s,phase):
    ring = RINGS[axis]
    i = ring.index(j)
    w, = [ring[k%12] for k in (i-1,i+1) if sign(axis,ring[k%12])==phase]
    a,b,c = j+62*s,w+62*s,j+62*(s+1)
    if b not in G[a] or c not in G[b]:
        raise ValueError('Passagem W–J indisponível')
    return w


def audit():
    intersections = Counter()
    for a,b in combinations(RINGS,2):
        shared = set(RINGS[a]) & set(RINGS[b])
        intersections[len(shared & set(W)),len(shared & set(J))] += 1
    checked = 0
    for axis,ring in RINGS.items():
        for i,j in enumerate(ring[::2]):
            if j not in J or sign(axis,ring[2*i-1]) == sign(axis,ring[2*i+1]):
                raise ValueError('Alternância inválida')
        for s in (1,3,6):
            for i,u in enumerate(ring):
                h = bfs(s*62+u,axis)
                for n in range(10):
                    for j,v in enumerate(ring):
                        d = max(min(abs(j-i),12-abs(j-i)),abs(2*n+j%2-i%2))
                        if h[(s+n)*62+v] != d:
                            raise ValueError('Distância de ciclo divergente')
                        checked += 1
    matches = sum(set(receivers(k,s)) == set(pts)&set(J)
                  for k,pts in BRIDGES.items() for s in range(1,10))
    start = 3*62+37
    h,r = bfs(start),bfs(start,'AB')
    return dict(crossings={f'{w}W+{j}J':n for (w,j),n in intersections.items()},
                routes=checked,minimax=matches,
                J6=[dict(advance=i,ring=r[start+62*i],full=h[start+62*i]) for i in range(10)])
