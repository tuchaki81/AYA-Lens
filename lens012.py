"""Open geometry, residual memory and global query planning. Python 3.11+."""
import argparse
from collections import Counter
from copy import deepcopy
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import sqlite3
from statistics import mean

from lens import CUBE, WORLD, PAIRS, edge, network, route, classify
from lens010 import BASE, DEMO, imagine
from lens011 import contributions, investigate

MASK = {e: sum(1 << i for i,g in enumerate(WORLD) if e in g) for e in PAIRS}
ALL = (1 << len(WORLD))-1


def compatible(yes, no=()):
    m = ALL
    for e in yes:
        m &= MASK[e]
    for e in no:
        m &= ~MASK[e]
    return m


def paths(observed):
    """All simple length-three paths, oriented by the middle edge."""
    s = set(observed)
    result = {}
    for b,c in sorted(s):
        for a in '12345678':
            if a in (b,c) or edge(a,b) not in s:
                continue
            for d in '12345678':
                if d in (a,b,c) or edge(c,d) not in s or edge(a,d) in s:
                    continue
                result.setdefault(edge(a,d), []).append(a+b+c+d)
    return result


def open_pairs(m):
    return [e for e in sorted(PAIRS) if m & MASK[e] not in (0,m)]


def torus(e):
    i,j = map(int,e)
    dest = 17*(8*(i-1)+j-1) % 64
    return route(network(), dest)


TICKS = {e: 2*(len(torus(e))-1) for e in PAIRS}


def after(m,e,weighted):
    yes = m & MASK[e]
    no = m ^ yes
    if not yes or not no:
        raise ValueError('Consulta já decidida')
    return (m.bit_count()*(TICKS[e] if weighted else 1)
            + optimum(yes,weighted)[0] + optimum(no,weighted)[0])


@lru_cache(maxsize=65536)
def optimum(m,weighted=False):
    """Sum of costs over equally likely worlds, then lexical tie break."""
    if not m:
        raise ValueError('Base impossível')
    if m.bit_count() == 1:
        return 0,None
    return min((after(m,e,weighted),e) for e in open_pairs(m))


@lru_cache(maxsize=512)
def tick_range(m):
    """Best and worst travel among all minimum-query trees (sum over worlds)."""
    if m.bit_count()==1:
        return 0,0
    costs = []
    for e in open_pairs(m):
        if after(m,e,False) == optimum(m,False)[0]:
            a,b = tick_range(m & MASK[e]),tick_range(m & ~MASK[e])
            costs.append([m.bit_count()*TICKS[e]+x+y for x,y in zip(a,b)])
    return min(x for x,y in costs),max(y for x,y in costs)


def decision(m,weighted):
    total,e = optimum(m,weighted)
    node = dict(worlds=m.bit_count(), query=e, expected_cost=total/m.bit_count())
    if e:
        node.update(route=torus(e), ticks=TICKS[e],
                    present=decision(m & MASK[e],weighted),
                    absent=decision(m & ~MASK[e],weighted))
    else:
        node['cube'] = sorted(WORLD[m.bit_length()-1])
    return node


def evaluate(node, g):
    queries = ticks = 0
    while node['query']:
        queries += 1
        ticks += node['ticks']
        node = node['present' if node['query'] in g else 'absent']
    if node['cube'] != sorted(g):
        raise ValueError('Árvore inconsistente')
    return queries,ticks


def cycle(old, incoming, **kwargs):
    # Keep 011's provenance, prospective target plans and conflict checks.
    r = investigate(old,incoming,**kwargs)
    m = compatible(r['observed'],r['absent'])
    gs = [g for i,g in enumerate(WORLD) if m & (1<<i)]
    geom = paths(r['observed'])
    lineage = deepcopy(old.get('lineage',{}))
    for e in sorted(geom.keys() | r['dreams'].keys() | lineage.keys()):
        item = lineage.setdefault(e,dict(first=r['visit'],paths=[],parents=[]))
        for path in geom.get(e,[]):
            if path not in item['paths']:
                item['paths'].append(path)
        for parents in r['dreams'].get(e,{}).get('parents',[]):
            if parents not in item['parents']:
                item['parents'].append(parents)
        item['refuted_parents'] = sorted({p for pair in item['parents'] for p in pair
                                          if classify(gs,p)=='no'})
        r['verdicts'][e] = classify(gs,e)
    r['lineage'] = lineage
    r['changes'] = {e:[v,r['verdicts'][e]] for e,v in old.get('verdicts',{}).items()
                    if r['verdicts'][e]!=v}
    r['reactivated'] = sorted(e for e in old.get('lineage',{})
        if e in r['changes'] or old['lineage'][e] != lineage[e])
    r['open_geometry'] = sorted(set(geom) & set(open_pairs(m)))
    r['global'] = {'queries':decision(m,False), 'ticks':decision(m,True)}
    r['ticks_at_min_queries'] = [v/m.bit_count() for v in tick_range(m)]
    for node in r['global'].values():
        costs = [evaluate(node,g) for g in gs]
        node['mean_queries'],node['mean_ticks'] = map(mean,zip(*costs))
    # A popular claim cannot change the cube family. Preserve contrary records.
    alerts = {}
    for e in sorted(PAIRS):
        votes = {v:sorted(k for k,row in r['records'].items() if sign+e in row['claims'])
                 for v,sign in [('yes','+'),('no','-')]}
        if not any(votes.values()):
            continue
        truth = classify(gs,e)
        majority = max(votes,key=lambda v:len(votes[v])) if len(votes['yes'])!=len(votes['no']) else None
        alerts[e] = dict(records=votes, majority=majority, verdict=truth,
                         contradicted=bool(majority and truth not in ('unknown',majority)))
    r['claims_audit'] = alerts
    return r


def visit(path=None,sources=None,ideas=(),**kwargs):
    sources = dict(sources or {})
    def advance(old):
        if ideas:
            sources['visit-'+str(old.get('visit',0)+1)] = sorted(set(ideas))
        return cycle(old,sources,**kwargs)
    if path is None:
        return advance({})
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS aya012(id INTEGER PRIMARY KEY, report TEXT)')
            row = db.execute('SELECT report FROM aya012 ORDER BY id DESC LIMIT 1').fetchone()
            r = advance(json.loads(row[0]) if row else {})
            db.execute('INSERT INTO aya012(report) VALUES (?)',(json.dumps(r),))
        return r
    finally:
        db.close()


def geometry_test(k):
    rows = []
    for base in combinations(sorted(CUBE),k):
        m = compatible(base)
        u = open_pairs(m)
        q = sorted(paths(base).keys() & set(u))
        if q:
            rows.append([mean(e in CUBE for e in pool) for pool in (q,u)] +
                        [mean(after(m,e,False)/m.bit_count() for e in pool) for pool in (q,u)])
    return dict(k=k, eligible=len(rows), **dict(zip(
        ('hit_path','hit_random','cost_path','cost_random'),
        [round(mean(col),8) for col in zip(*rows)])))


def residual_test(k):
    counts = Counter()
    bases = {t for g in WORLD for t in combinations(sorted(g),k)}
    for t in bases:
        m = compatible(t)
        if any(m & MASK[e] in (0,m) for e in DEMO):
            continue
        counts['bases'] += 1
        dreams = imagine(set(t) | DEMO,2)
        for e,v in dreams.items():
            if v['level'] != 2 or m & MASK[e] in (0,m):
                continue
            parents = {a for pair in v['parents'] for a in pair
                       if a in dreams and dreams[a]['level']==1}
            for a in parents:
                n = m & ~MASK[a]
                if n in (0,m):
                    continue
                counts['events'] += 1
                counts['yes' if n & MASK[e]==n else 'no' if not n & MASK[e] else 'unknown'] += 1
    return dict(k=k, unknown=counts['unknown'], **{x:counts[x] for x in ('yes','no','bases','events')})


def benchmark():
    return dict(geometry=[geometry_test(k) for k in range(3,9)],
                residual=[residual_test(k) for k in range(4,9)])


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmark',action='store_true')
    p.add_argument('--memorial',action='store_true')
    p.add_argument('--memory',type=Path)
    p.add_argument('--ideas',nargs='*')
    p.add_argument('--observed',nargs='+',default=[])
    p.add_argument('--absent',nargs='+',default=[])
    p.add_argument('--target')
    p.add_argument('--depth',type=int,choices=range(1,8),default=2)
    p.add_argument('--horizon',type=int,choices=range(1,6),default=2)
    a = p.parse_args()
    try:
        if a.benchmark:
            if a.memorial or a.memory or a.ideas is not None or a.observed or a.absent or a.target or a.depth!=2 or a.horizon!=2:
                p.error('O benchmark é fixo e isolado')
            result = benchmark()
        else:
            sources,records = contributions() if a.memorial else ({},{})
            ideas = a.ideas if a.ideas is not None else ([] if a.memorial or a.memory else DEMO)
            result = visit(a.memory,sources,ideas,records=records,observed=a.observed,
                           absent=a.absent,target=a.target,depth=a.depth,horizon=a.horizon)
        print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))
    except (ValueError, OSError, KeyError, sqlite3.Error) as exc:
        p.error(str(exc))
