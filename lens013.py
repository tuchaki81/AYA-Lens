"""AYA Lens 013 · Multiscale cell and open collective memory."""
import argparse
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import sqlite3

from lens import PAIRS, WORLD, classify
from lens010 import BASE, DEMO
from lens011 import contributions
from lens012 import cycle, compatible, open_pairs, MASK, evaluate
from nucleo013 import BRIDGES, RINGS, receivers, step, bfs, audit

KEYS = sorted(BRIDGES)
ADDRESS = {e:KEYS[i%len(KEYS)] for i,e in enumerate(sorted(PAIRS))}
DIST = bfs(62+37)  # J6 at scale 1


def addresses(offset):
    return {e:KEYS[(i+offset)%len(KEYS)] for i,e in enumerate(sorted(PAIRS))}


def carry(seeds,depth=2,erase=(),offset=0,replicas=2):
    """Each axis pools delivered packets. New pairs enter the next round."""
    if not 1 <= depth <= 7 or not set(seeds) <= PAIRS or not set(erase) <= set(range(1,31)):
        raise ValueError('Escala, par ou receptor inválido')
    mapping = addresses(offset)
    active = set(seeds)
    history,parents = [],{}
    for s in range(1,depth+1):
        phase = 1 if s%2 else -1
        pools = {axis:set() for axis in RINGS}
        packets = {}
        for key in KEYS:
            a,b = key[:2],key[2:]
            copies = {}
            for j in receivers(key,s)[:replicas]:
                if j-31 in erase:
                    continue
                copies['J'+str(j-31)] = ['W'+str(step(axis,j,s,phase)-19) for axis in (a,b)]
            batch = sorted(e for e in active if mapping[e]==key)
            if batch:
                packets[key] = dict(pairs=batch,copies=copies)
                if copies:
                    pools[a].update(batch)
                    pools[b].update(batch)
        delivered = set().union(*pools.values())
        new = {}
        for axis,pairs in pools.items():
            for x,y in combinations(sorted(pairs),2):
                ends = set(x)^set(y)
                if len(ends)!=2:
                    continue
                pair = ''.join(sorted(ends))
                if pair not in active:
                    new.setdefault(pair,[]).append([axis,x,y])
        for pair,origins in new.items():
            parents.setdefault(pair,dict(scale=s+1,origins=origins))
        history.append(dict(scale=s,phase=phase,packets=packets,lost=sorted(active-delivered),
                            delivered=sorted(delivered),generated=sorted(new)))
        active = delivered | set(new)
    return dict(rounds=history,parents=parents,available=sorted(active))


def plan(m,depth,erase=(),offset=0):
    """Exact global tree for readout from J6. Each read returns to its origin."""
    mapping = addresses(offset)
    slots = {key:[j for j in receivers(key,depth+1) if j-31 not in erase] for key in KEYS}
    address = {e:min((2*DIST[62*(depth+1)+j],j-31) for j in slots[key])
               for e,key in mapping.items() if slots[key]}

    @lru_cache(None)
    def solve(state):
        if state.bit_count()==1:
            return 0,dict(query=None,cube=sorted(WORLD[state.bit_length()-1]))
        best = float('inf'),None
        for e in open_pairs(state):
            if e not in address:
                continue
            ticks,j = address[e]
            left,a = solve(state & MASK[e])
            right,b = solve(state & ~MASK[e])
            total = left+right+state.bit_count()*ticks
            if total < best[0]:
                best = total,dict(query=e,ticks=ticks,receiver='J'+str(j),
                                  bridge=mapping[e],present=a,absent=b)
        return best
    cost,node = solve(m)
    if node is None:
        return dict(resolved=False)
    gs = [g for i,g in enumerate(WORLD) if m & (1<<i)]
    queries = sum(evaluate(node,g)[0] for g in gs)
    return dict(resolved=True,mean_queries=queries/len(gs),mean_ticks=cost/len(gs),tree=node)


def run(old,sources,ideas=(),erase=(),depth=2,**kwargs):
    incoming = dict(sources)
    if ideas:
        incoming['visit-'+str(old.get('visit',0)+1)] = sorted(set(ideas))
    r = cycle(old,incoming,depth=depth,**kwargs)
    m = compatible(r['observed'],r['absent'])
    # Prior generated questions are reactivated by new context, never as facts.
    past = old.get('nucleus',{}).get('parents_history',{})
    cues = set(ideas) | set(r['observed'])-set(old.get('observed',[])) | set(r['absent'])-set(old.get('absent',[]))
    cues.update(e for k,pairs in incoming.items() if k not in old.get('sources',{}) for e in pairs)
    recall = sorted(e for e in past if set(e).intersection(''.join(cues)))
    seeds = set(r['observed']) | set(r['origins']) | set(recall)
    n = carry(seeds,depth,erase)
    n['recall'] = recall
    n['new_vs_012'] = sorted(set(n['parents'])-set(r['dreams']))
    n['readout'] = plan(m,depth,erase)
    gs = [g for i,g in enumerate(WORLD) if m & (1<<i)]
    n['verdicts'] = {e:classify(gs,e) for e in n['available']}
    n['open'] = sorted(set(n['available']) & set(open_pairs(m)))
    n['lost_seeds'] = sorted(set().union(*(x['lost'] for x in n['rounds'])) & seeds)
    n['parents_history'] = {**old.get('nucleus',{}).get('parents_history',{}),**n['parents']}
    n['erase'] = sorted(set(erase))
    r['nucleus'] = n
    return r


def visit(path=None,sources=None,**options):
    if not path:
        return run({},sources or {},**options)
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS aya013(id INTEGER PRIMARY KEY, report TEXT)')
            row = db.execute('SELECT report FROM aya013 ORDER BY id DESC LIMIT 1').fetchone()
            r = run(json.loads(row[0]) if row else {},sources or {},**options)
            db.execute('INSERT INTO aya013(report) VALUES (?)',(json.dumps(r),))
        return r
    finally:
        db.close()


def benchmark():
    r = visit(ideas=DEMO,target='57')
    n = r['nucleus']
    seeds = BASE | DEMO
    def preserved(erase,replicas=2):
        return all(seeds <= set(x['delivered']) for x in carry(seeds,2,erase,replicas=replicas)['rounds'])
    worlds = [g for g in WORLD if BASE <= g]
    models = {'012':r['global']['ticks'],'013':n['readout']['tree']}
    scores = {}
    for name,model in models.items():
        costs = [evaluate(model,g) for g in worlds]
        scores[name] = dict(first=model['query'],identified=len(costs),
                            queries=sum(q for q,t in costs),ticks=sum(t for q,t in costs))
    sensitivity = []
    for offset in range(len(KEYS)):
        trial = plan(compatible(BASE),2,offset=offset)
        sensitivity.append(dict(offset=offset,queries=trial['mean_queries'],
                                ticks=trial['mean_ticks'],generated=len(carry(seeds,offset=offset)['parents'])))
    return dict(geometry=audit(),readout=scores,sensitivity=sensitivity,
                assumptions=dict(ideas=sorted(DEMO),observed=sorted(BASE),depth=2),
                generated012=sorted(r['dreams']),generated013=sorted(n['parents']),
                one_copy_control=dict(single=sum(preserved([i],1) for i in range(1,31)),
                                      double=sum(preserved(p,1) for p in combinations(range(1,31),2))),
                single_erasures_ok=sum(preserved([i]) for i in range(1,31)),
                double_erasures_ok=sum(preserved(p) for p in combinations(range(1,31),2)))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmark',action='store_true')
    p.add_argument('--memory',type=Path)
    p.add_argument('--memorial',action='store_true')
    p.add_argument('--ideas',nargs='*')
    p.add_argument('--target')
    p.add_argument('--depth',type=int,default=2,choices=range(1,8))
    p.add_argument('--erase',nargs='+',type=int,default=[])
    p.add_argument('--observed',nargs='+',default=[])
    p.add_argument('--absent',nargs='+',default=[])
    a = p.parse_args()
    try:
        if a.benchmark:
            if a.memory or a.memorial or a.ideas is not None or a.target or a.erase or a.observed or a.absent or a.depth!=2:
                p.error('O benchmark é fixo')
            out = benchmark()
        else:
            sources,records = contributions() if a.memorial else ({},{})
            ideas = a.ideas if a.ideas is not None else ([] if a.memory or a.memorial else DEMO)
            out = visit(a.memory,sources,records=records,ideas=ideas,depth=a.depth,
                        target=a.target,erase=a.erase,observed=a.observed,absent=a.absent)
        print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))
    except (ValueError,OSError,KeyError,sqlite3.Error) as exc:
        p.error(str(exc))
