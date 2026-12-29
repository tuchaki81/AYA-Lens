"""Antipodal reconstruction, geometric limits and matched public trials."""
import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
from math import dist, isclose
from pathlib import Path

import lens017 as prior
from chromatic014 import GROUPS, describe, restore, rgb
from lens import edge
from lens016 import heuristic
from nucleo013 import CUBES5, G, J, RINGS, W, X
from protocol002 import canonical, loads

SOURCE = Path(__file__).with_name('aya-lens-017-claude-contribution.md')
ORIGINAL = SOURCE.read_text(encoding='utf-8').split('## Method card')[1].splitlines()[1]
SHORT = ('From each balanced complete bipartite graph remove each possible perfect matching '
         'containing the pole pair. Keep graphs covering observations. '
         'Target in all/none/some but not all: yes/no/unknown.')
CARDS = dict(poles=prior.METHOD, pairing=ORIGINAL, compact=SHORT)
SIZES = {'cube':8,'six-cycle':6}


def lineage():
    chain = []
    for i,(name,text) in enumerate(CARDS.items(),1):
        entry = dict(author=['AYA Lens 017','Claude (Anthropic)','GPT'][i-1],
                     method=text,revision=['Partial pole heuristic','Complete matching rule',
                     'Compressed formulation of the Claude contribution'][i-1],
                     counterexample=['May abstain on forced targets','Scope limited to Q3 and C6',
                                     'Reader comprehension remains untested'][i-1])
        chain = prior.append(chain,entry,str(i))
    return chain


def graph(left,right):
    return {edge(a,b) for a in left for b in right}


@lru_cache(maxsize=64)
def models(n,poles):
    """Orient each split once. Pair the poles before permuting remaining vertices."""
    vertices = set('12345678'[:n])
    prior.check(n in (6,8) and type(poles) is str and len(poles)==2 and
                poles[0]<poles[1] and set(poles)<=vertices,'Invalid size or poles')
    p,q = poles
    rest = vertices-set(poles)
    rows = []
    for a in combinations(sorted(rest),n//2-1):
        b = sorted(rest-set(a))
        left,right = p+''.join(a),q+''.join(b)
        full = graph(left,right)
        for perm in permutations(b):
            missing = frozenset({poles}|{edge(u,v) for u,v in zip(a,perm)})
            rows.append((left,right,missing,frozenset(full-missing)))
    return tuple(rows)


def surviving(item):
    n = SIZES[item['shape']]
    pairs = {a+b for a,b in combinations('12345678'[:n],2)}
    yes,no = set(item['observed']),set(item.get('absent',[]))
    prior.check(yes|no|{item['target']} <= pairs,'Use ordered pairs in range')
    options = models(n,item['poles'])
    live = [row for row in options if yes<=row[3] and not no & row[3]]
    prior.check(live,'No compatible graph. Check positive and negative evidence')
    return pairs,live


def solve(item):
    pairs,live = surviving(item)
    t = item['target']
    present = set.intersection(*(set(r[3]) for r in live))
    absent = pairs-set.union(*(set(r[3]) for r in live))
    opposite = set.intersection(*(set(r[2]) for r in live))
    witnesses = {}
    for a,b,holes,edges in live:
        witnesses.setdefault('present' if t in edges else 'absent',
                             dict(sides=[a,b],antipodes=sorted(holes),edges=sorted(edges)))
    return dict(verdict='yes' if t in present else 'no' if t in absent else 'unknown',
                compatible=len(live),forced_present=sorted(present),forced_absent=sorted(absent),
                forced_antipodes=sorted(opposite),open=sorted(pairs-present-absent),witnesses=witnesses)


def independent(n,poles):
    """Enumerate labeled templates without using a bipartition or matching."""
    p,q = poles
    graphs = set()
    for perm in permutations(sorted(set('12345678'[:n])-set(poles))):
        order = p+''.join(perm)+q
        if n==8:
            g = {edge(order[i],order[j]) for i,j in combinations(range(8),2) if i^j in (1,2,4)}
        else:
            ring = order[:3]+q+order[3:5]
            g = {edge(a,b) for a,b in zip(ring,ring[1:]+ring[:1])}
        graphs.add(frozenset(g))
    return graphs


def pairset(vs):
    return set(combinations(sorted(vs),2))


def dual(vs,links):
    """Recover all cross-side holes and test if they form a geometric antipodal matching."""
    start = min(vs)
    side = {start:0}
    queue = [start]
    for u in queue:
        for v in sorted(vs):
            if tuple(sorted((u,v))) in links:
                if v not in side:
                    side[v] = 1-side[u]
                    queue.append(v)
                prior.check(side[u]!=side[v],'Non-bipartite geometry')
    prior.check(set(side)==set(vs) and sum(side.values())*2==len(vs),'Invalid split')
    holes = {(u,v) for u,v in pairset(vs)-links if side[u]!=side[v]}
    counts = Counter(x for pair in holes for x in pair)
    opposite = {(u,v) for u,v in pairset(vs) if dist(X[u],tuple(-x for x in X[v]))<1e-8}
    return dict(edges=len(links),holes=sorted(map(list,holes)),
                missing_per_vertex=sorted({counts[x] for x in vs}),
                exact=all(counts[x]==1 for x in vs) and holes==opposite)


def geometry():
    cubes = {}
    for k,vs in CUBES5.items():
        links = {(u,v) for u,v in pairset(vs) if isclose(dist(X[u],X[v]),2)}
        cubes[k] = dual(vs,links)
    shared = {}
    for a,b in combinations(CUBES5,2):
        common = sorted(CUBES5[a]&CUBES5[b])
        shared[a+b] = dict(pair=common,confirmed=all(common in cubes[k]['holes'] for k in (a,b)))
    rings = {}
    for k,ring in RINGS.items():
        links = {(u,v) for u,v in pairset(ring) if v+62 in G[u+62]}
        row = dict(raw=dual(ring,links))
        for name,kind in [('J',J),('W',W)]:
            vs = set(ring)&set(kind)
            neighbors = {u:{v for v in ring if tuple(sorted((u,v))) in links} for u in vs}
            projected = {(u,v) for u,v in pairset(vs) if neighbors[u]&neighbors[v]}
            row[name] = dual(vs,projected)
        rings[k] = row
    colors = []
    for group,other in [('RGBW','CMYK'),('CMYK','RGBW')]:
        for u in GROUPS[group]:
            adjacent = [v for v in GROUPS[other] if dist(X[u-1],X[v-1])==2]
            v, = set(GROUPS[other])-set(adjacent)
            recovered = restore('???',rgb(v))
            prior.check(recovered.get('vertex')==u,'Complement mismatch')
            colors.append(dict(source=describe(u),neighbors=adjacent,missing=describe(v),
                               recovered=describe(recovered['vertex'])))
    return dict(cubes=cubes,shared=shared,rings=rings,colors=colors)


def benchmark():
    checked = {}
    for n in (6,8):
        for a,b in combinations('12345678'[:n],2):
            gs = independent(n,a+b)
            rows = models(n,a+b)
            prior.check(len(gs)==len(rows) and gs=={r[3] for r in rows},'Template mismatch')
        checked[str(n)] = dict(pole_pairs=n*(n-1)//2,graphs_per_pair=len(gs))
    totals = {}
    example = None
    for seed in range(200):
        for block,items in prior.tasks(seed).items():
            c = totals.setdefault(block,Counter())
            for item,truth in items:
                h = heuristic(item,True)
                result = solve(item)
                c['n'] += 1
                c['heuristic'] += h==truth
                c['underclaims'] += h=='unknown' and h!=truth
                c['matching'] += result['verdict']==truth
                c['candidate_checks'] += len(models(SIZES[item['shape']],item['poles']))
                c['survivors'] += result['compatible']
                if h!=truth and not example:
                    example = dict(seed=seed,item=item,heuristic=h,exact=result)
    return dict(seeds=[0,199],families=checked,blocks=totals,example=example,
                card_bits={k:len(canonical(dict(method=v)).encode())*8 for k,v in CARDS.items()},
                geometry=geometry())


def trial(mode,seed,percent=100,response=None,baseline=None):
    prior.check(mode in ('none',*CARDS) and 1<=percent<=100,'Invalid arm or percentage')
    chain = lineage()
    if mode=='none':
        prior.check(percent==100 and baseline is None,'Control requires no extra options')
    else:
        chain = chain[:list(CARDS).index(mode)+1]
        if percent<100:
            words = CARDS[mode].split()
            keep = len(words)*percent//100
            prior.check(keep>0,'No words retained')
            chain = prior.append(chain,dict(author='Lens 018',method=' '.join(words[:keep]),
                revision=f'Prefix retaining {percent} percent rounded down',counterexample=''),'4')
    arm = 'none' if mode=='none' else 'card'
    if response is None:
        prior.check(baseline is None,'Missing response')
        return prior.packet(seed,arm,chain)
    row = prior.record(seed,arm,chain,'',response)
    row.update(condition=mode,retained_percent=percent)
    if baseline is not None:
        return prior.compare(prior.record(seed,'none',chain,'',baseline),row)
    return row


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['benchmark','solve','geometry','lineage','packet','score'])
    p.add_argument('--mode',choices=['none',*CARDS],default='none')
    p.add_argument('--seed',type=int,default=18001)
    p.add_argument('--percent',type=int,default=100)
    for field in ('item','response','baseline'):
        p.add_argument('--'+field,type=Path)
    a = p.parse_args()
    def read(path):
        prior.check(path is not None,'Missing file')
        return loads(path.read_text(encoding='utf-8'))
    if a.action=='solve':
        return solve(read(a.item))
    if a.action in ('geometry','benchmark','lineage'):
        return {'geometry':geometry,'benchmark':benchmark,'lineage':lineage}[a.action]()
    if a.action=='packet':
        return trial(a.mode,a.seed,a.percent)
    answer = read(a.response)
    prior.check(type(answer) is dict,'Supply a response object')
    control = read(a.baseline) if a.baseline else None
    prior.check(not a.baseline or type(control) is dict,'Invalid baseline')
    return trial(a.mode,a.seed,a.percent,answer,control)


if __name__=='__main__':
    try:
        print(json.dumps(main(),indent=2,allow_nan=False))
    except (KeyError,ValueError,TypeError,OSError) as exc:
        raise SystemExit(f'Check inputs. {exc}')
