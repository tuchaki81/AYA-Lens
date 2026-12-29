"""AYA DCD binary addresses, activation, orientation and multiscale routes."""
from collections import Counter, deque
from itertools import combinations, permutations
from geometry003 import CUBES, R, W, V, nb, dist
from nucleo013 import build

NAMES = ('black','blue','green','cyan','red','magenta','yellow','white')
Y = tuple(range(1,9))
GROUPS = {'RGBW':(2,3,5,8), 'CMYK':(1,4,6,7)}
FACES = {w-19:sorted(v+1 for v in nb(w,V) if v < 8) for w in W}
CHANNELS = 'RGB'


def rgb(n):
    if type(n) is not int or n not in Y:
        raise ValueError('Expected a reference address from 1 to 8')
    return f'{n-1:03b}'


def address(bits):
    if not isinstance(bits,str) or len(bits)!=3 or set(bits)-set('01'):
        raise ValueError('Expected three binary channels')
    return int(bits,2)+1


def turn(n,phase=1):
    rgb(n)
    return n*pow(2,phase%6,9)%9


def describe(n):
    bits = rgb(n)
    cmy = rgb(9-n)
    return dict(vertex=n,name=NAMES[n-1],rgb=bits,cmy=cmy,
                cmyk='0001' if n==1 else cmy+'0',
                tetrahedron='RGBW' if bits.count('1')%2 else 'CMYK',
                opposite=9-n,next=turn(n))


def mix(vertices,subtractive=False):
    rows = [rgb(n) for n in vertices]
    if not rows:
        raise ValueError('Select at least one vertex')
    return address(''.join(map(min if subtractive else max,zip(*rows))))


def activate(trio):
    values = list(trio)
    bits = [rgb(n) for n in values]
    if len(values)!=3 or len(set(values))!=3 or not any(
            set(values)<=set(group) for group in GROUPS.values()):
        raise ValueError('Use three distinct vertices of one tetrahedron')
    majority = address(''.join('1' if c.count('1')>=2 else '0' for c in zip(*bits)))
    if majority != sum(values)-9:
        raise ArithmeticError('Activation mismatch')
    return majority


def restore(first,opposite):
    """Decode erasures in a complementary address pair. Never guess missing bits."""
    if any(len(x)!=3 or set(x)-set('01?') for x in (first,opposite)):
        raise ValueError('Use three characters from 0, 1, ?')
    bits = ''
    for x,y in zip(first,opposite):
        if x==y!='?':
            return dict(status='conflict')
        bits += x if x!='?' or y=='?' else str(1-int(y))
    if '?' in bits:
        return dict(status='unknown',bits=bits)
    return dict(status='recovered',bits=bits,vertex=address(bits))


def delta(a,b):
    return ''.join(c for c,x,y in zip(CHANNELS,rgb(a),rgb(b)) if x!=y)


def terminals():
    for f,(a,b) in FACES.items():
        for u,v in ((a,b),(b,a)):
            for c in CHANNELS:
                yield (f,u,'OUT',c),(f,v,'IN',c)


def orientations():
    legal = rotated = anchored = 0
    edges = [(i,j) for i,j in combinations(range(8),2) if dist(i,j)==2]
    for p in permutations(Y):
        if any(((p[i]-1)^(p[j]-1)).bit_count()!=1 for i,j in edges):
            continue
        legal += 1
        if all(p[R[i]]==turn(p[i]) for i in range(8)):
            rotated += 1
            anchored += p[0]==1
    return [legal,rotated,anchored]


def routes(graph,face):
    start=19+face
    goal=6*62+R[R[R[start]]]
    hops={goal:0}
    queue=deque([goal])
    while queue:
        u=queue.popleft()
        for v in graph[u]:
            if v not in hops:
                hops[v]=hops[u]+1
                queue.append(v)
    def walk(u,path):
        if u==goal:
            yield path
        for v in graph[u]:
            if hops.get(v)==hops[u]-1:
                yield from walk(v,path+[v])
    yield from walk(start,[start])


def route_audit():
    graph=build(6)
    rows=[]
    polar={f for f,e in FACES.items() if {3,6}.intersection(e)}
    for f in FACES:
        paths=list(routes(graph,f))
        counts=[0]*5
        traces=Counter()
        face_sequences=Counter()
        union=same=0
        for path in paths:
            vs=[i%62 for i in path if i%62<20]
            ws=tuple(i%62-19 for i in path if i%62 in W)
            if len(path)!=10 or len(vs)!=3 or len(ws)!=4:
                raise ValueError('Unexpected route shape')
            face_sequences[ws]+=1
            same+=all((w in polar)==(f in polar) for w in ws)
            union+=set(vs)<=CUBES[0]|CUBES[1]
            for i,cube in enumerate(CUBES):
                counts[i]+=set(vs)<=cube
            if set(vs)<=CUBES[0]:
                a,b,c=[v+1 for v in vs]
                channels=[delta(a,b),delta(b,c),delta(*FACES[f])]
                if sorted(channels)!=sorted(CHANNELS):
                    raise ValueError('Unexpected channel change')
                traces[f'{a}{b}{c}']+=1
        rows.append(dict(face=f,edge=FACES[f],polar=f in polar,paths=len(paths),
                         face_sequences=len(face_sequences),same_family=same,
                         per_cube=counts,mixed=union-sum(counts[:2]),rgb_traces=dict(traces)))
    return rows


def audit():
    classes=Counter()
    for i,j in combinations(Y,2):
        h=len(delta(i,j))
        if dist(i-1,j-1)!=2*h:
            raise ValueError('Interior metric mismatch')
        classes[h]+=1
    return dict(cross_scale_triples=cross_scale_triples(),crosswalk=crosswalk(),face_failures=losses(),parity=parity(),palette=[describe(i) for i in Y], pair_classes=[classes[i] for i in (1,2,3)],
                orientations=orientations(),routes=route_audit(),
                triples={''.join(map(str,t)):activate(t) for v in GROUPS.values() for t in combinations(v,3)},
                ports=len({x[:3] for p in terminals() for x in p}),
                terminals=len({x for p in terminals() for x in p}),
                links=len(list(terminals())))


def crosswalk():
    """Match DCD-001 faces and vertices to the cell by geometry."""
    from pathlib import Path
    from math import dist as distance
    from geometry003 import X
    import json
    old = json.loads(Path(__file__).with_name('dcd001-architecture.json').read_text())
    mapped = []
    for p in old['vertices']:
        v, = [i for i in V if distance(p,X[i])<1e-10]
        mapped.append(v)
    rows = []
    for region in old['regions']:
        f, = [w for w,pair in FACES.items() if pair==region['Ys']]
        if set(nb(19+f,V)) != {mapped[v] for v in region['vertices']}:
            raise ValueError('Face incidence mismatch')
        rows.append(dict(F=region['face'],W=f,edge=region['Ys'],axis=delta(*FACES[f])))
    return dict(old_index_to_V=[v+1 for v in mapped],faces=rows)


def losses():
    rows=[]
    for n in range(13):
        total=connected=reachable=0
        for missing in combinations(FACES,n):
            labels={i:i for i in Y}
            for f,(a,b) in FACES.items():
                if f not in missing:
                    old,new=labels[a],labels[b]
                    labels={i:new if k==old else k for i,k in labels.items()}
            total+=1
            connected+=len(set(labels.values()))==1
            reachable+=sum(labels[a]==labels[b] for a,b in combinations(Y,2))
        rows.append(dict(failed_faces=n,configurations=total,connected=connected,
                         connected_fraction=connected/total,mean_reachable_pairs=reachable/(28*total)))
    return rows


def frame_valid(sequence,phase):
    return list(sequence)==[turn(n,phase) for n in Y]


def parity():
    rows=[]
    for weight in range(4):
        trials=detected=0
        for n in Y:
            for mask in range(8):
                if mask.bit_count()==weight:
                    other=((n-1)^mask)+1
                    trials+=1
                    detected+=describe(n)['tetrahedron']!=describe(other)['tetrahedron']
        rows.append(dict(flips=weight,trials=trials,detected=detected))
    return rows


def cross_scale_triples():
    """Count two-hop neighbor triples without assigning RGB outside cube zero."""
    from math import dist as distance, isclose
    from geometry003 import X
    graph=build(11)
    verified=0
    for s in range(1,10):
        for cube in CUBES:
            for v in cube:
                target=(s+1)*62+v
                possible={z-s*62 for u in graph[target] for z in graph[u]}
                triple=(possible & cube)-{v}
                neighbors={i for i in cube if isclose(distance(X[v],X[i]),2)}
                if triple!=neighbors or len(triple)!=3:
                    raise ArithmeticError('Neighbor triple mismatch')
                if cube==CUBES[0] and activate([i+1 for i in triple])!=v+1:
                    raise ArithmeticError('Cross-scale activation mismatch')
                verified+=1
    return verified
