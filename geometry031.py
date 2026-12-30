"""Exact parity-class recovery tests. All labels in the arithmetic are one-based."""
from collections import Counter
from itertools import combinations
from math import dist, isclose

from lens import network
from nucleo013 import CUBES, LEVEL, X, L
from protocol002 import require


def hypercube(n):
    require(type(n) is int and 2<=n<=12,'Use dimensions 2 to 12')
    size = 1 << n
    constant = (size//4)*(size+1)
    groups = [[i for i in range(size) if i.bit_count()%2==p] for p in (0,1)]
    for group in groups:
        require(sum(i+1 for i in group)==constant,'Unexpected sum')
        counts = [sum((i>>j)&1 for i in group) for j in range(n)]
        for missing in group:
            majority = sum(1<<j for j,k in enumerate(counts)
                           if 2*(k-((missing>>j)&1))>len(group)-1)
            require(majority==size-1-missing,'Recovery failure')
    return dict(dimension=n,vertices=size,group_sum=constant,voters=size//2-1,
                successful_erasures=size)


def experiment():
    graph = network()
    edges = [(a,b) for a in graph for b in graph[a] if a<b]
    distances = Counter((a^b).bit_count() for a,b in edges)
    # Color cell (x,y) and port j by the parity of x+y+j.
    colors = {i:(i//16+i//4%4+i%4)%2 for i in graph}
    require(all(colors[a]!=colors[b] for a,b in edges),'Non-bipartite network')
    recovered_torus = 0
    for i in graph:
        voters = [k for k in graph if colors[k]==colors[i] and k!=i]
        recovered = sum(1<<j for j in range(6) if sum((k>>j)&1 for k in voters)>len(voters)//2)
        recovered_torus += recovered==63-i
    # Compare scaled Euclidean cube neighbors to the opposite of the omitted
    # vertex. Test with local binary coordinates, not global vertex numbers.
    coords = [tuple(x*L**s for x in point) for s in range(LEVEL+1) for point in X]
    trials = 0
    for layer in range(LEVEL+1):
        for cube in CUBES:
            pts = {i:coords[62*layer+i] for i in cube}
            side = min(dist(pts[i],pts[j]) for i,j in combinations(cube,2))
            origin = min(cube)
            axes = sorted(i for i in cube if isclose(dist(pts[origin],pts[i]),side))
            words = {i:sum(1<<j for j,a in enumerate(axes)
                           if dist(pts[i],pts[a]) < dist(pts[i],pts[origin]))
                     for i in cube}
            require(set(words.values())==set(range(8)), 'Local frame error')
            for v,point in pts.items():
                opposite = max(cube,key=lambda i:dist(point,pts[i]))
                neighbors = [i for i in cube if isclose(dist(pts[opposite],pts[i]),side)]
                require(len(neighbors)==3 and all(isclose(dist(point,pts[i]),side*2**.5)
                                                  for i in neighbors),'Unexpected cube')
                recovered = sum(1<<j for j in range(3)
                                if sum((words[i]>>j)&1 for i in neighbors)>=2)
                require(recovered==words[opposite]==7-words[v], 'Local recovery failure')
                trials += 1
    # Five even-parity addresses in Q5, omitting 00000. Five voters
    # cannot recover 11111. The correct full class has fifteen voters.
    subset = [3,5,6,9,10]
    vote = sum(1<<j for j in range(5) if sum((x>>j)&1 for x in subset)>=3)
    return dict(hypercubes=[hypercube(n) for n in range(2,13)],
                partial_vote=dict(dimension=5,zero_based=subset,missing=0,vote=vote,opposite=31),
                torus=dict(nodes=len(graph),edges=len(edges),degrees=sorted({len(v) for v in graph.values()}),
                           q6_degree=6,complement_recoveries=recovered_torus,hamming_by_node_index={str(k):v for k,v in sorted(distances.items())}),
                dcd=dict(cubes=len(CUBES),layers=LEVEL+1,opposite_neighbor_triples=trials))
