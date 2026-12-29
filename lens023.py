"""Select a proposal channel from previous bases before scoring the new base."""
import argparse
import csv
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
import json
from math import comb, fsum
from pathlib import Path
from statistics import mean, median

from lens import PAIRS
from lens020 import GRAPHS, compatible, classify
from lens021 import BASE, flip
from lens022 import cases, compile_seed, generate, hits, read, record
from metrics002 import affinity, distance
from protocol002 import digest, require

HERE = Path(__file__).parent
SEED = read(HERE/'seed022.json')
PROGRAMS, LINEAGE = compile_seed(SEED)
CHANNELS = sorted(PROGRAMS)
POLICIES = ('global','nearest','icoer')
FEATURES = ('leaves','degree2','degree3','pole_edges','active_vertices','flip_overlap')
FIELDS = ['split','base',*FEATURES,'method','cases','world_targets','available_queries',
          'solved','random_exact','delta','delta_rate']


def signature(base):
    degree = Counter(''.join(sorted(base)))
    return [sum(d==i for d in degree.values()) for i in (1,2,3)] + [
        degree['3']+degree['6'],len(degree),sum(flip(e) in base for e in base)]


def held_out(train):
    """Choose only by membership and stable digest, never by scores."""
    forbidden = {frozenset(b) for b in train+[BASE]}
    used = set()
    for graph in sorted(tuple(sorted(g)) for g in GRAPHS):
        options = (b for b in combinations(graph,5) if b not in used and compatible(b,set()).bit_count()>1 and
                   all(frozenset(s) not in forbidden for s in combinations(b,4)))
        chosen = min(options,key=lambda b:digest(list(b)))
        used.add(chosen)
        yield set(chosen)


def random_max(scores,k):
    if not k:
        return Fraction()
    return Fraction(sum(v*comb(i,k-1) for i,v in enumerate(sorted(scores))),
                    comb(len(scores),k))


def evaluate(base,split):
    m = compatible(base,set())
    require(m>0,'Inconsistent observed edges')
    opened = sorted(p for p in PAIRS if classify(m,p)=='unknown')
    require(bool(opened),'No open targets')
    totals = defaultdict(Counter)
    for target in opened:
        scores = {q:hits(m,target,q) for q in opened if q!=target}
        pools = {'@baseline':generate(['dream','dream','path'],base,set())[0],
                 '@all':set(scores)}
        for name,(steps,hints) in PROGRAMS.items():
            pools[name] = generate(steps,base,hints-{target})[0]
        for name,pool in pools.items():
            eligible = pool & scores.keys()
            t = totals[name]
            t['available_queries'] += len(eligible)
            t['solved'] += max((scores[q] for q in eligible),default=0)
            t['random'] += random_max(scores.values(),len(eligible))
    count = len(opened)*m.bit_count()
    rows = {}
    for name,t in totals.items():
        d = t['solved']-t['random']
        rows[name] = dict(split=split,base=' '.join(sorted(base)),method=name,
                          cases=len(opened),world_targets=count,
                          available_queries=t['available_queries'],solved=t['solved'],
                          random_exact=str(t['random']),delta=round(float(d),10),
                          delta_rate=round(float(d/count),10),**dict(zip(FEATURES,signature(base))))
    return rows


def learn(training):
    memory = []
    for rows in training:
        row = rows['@all']
        require(row['split']=='train','Memory cannot include evaluation rows')
        memory.append(dict(base=row['base'],features=[row[k] for k in FEATURES],
                           rates={k:rows[k]['delta_rate'] for k in CHANNELS}))
    return dict(seed=digest(SEED),samples=memory)


def select(memory,base,policy):
    """This function cannot see outcomes, query pools or the target."""
    require(policy in POLICIES and memory['seed']==digest(SEED),'Invalid policy or archive')
    x = signature(base)
    samples = memory['samples']
    require(bool(samples) and all(r['base']!=' '.join(sorted(base)) for r in samples),
            'Need independent memory')
    if policy=='nearest':
        samples = sorted(samples,key=lambda s:(sum((a-b)**2 for a,b in zip(x,s['features'])),
                                               s['base']))[:12]
    weights = [affinity(distance(x,r['features']),12) if policy=='icoer' else 1
               for r in samples]
    estimates = {k:fsum(w*r['rates'][k] for w,r in zip(weights,samples))/fsum(weights)
                 for k in CHANNELS}
    # An off switch with zero estimated advantage and zero query cost.
    best = min(CHANNELS,key=lambda k:(-estimates[k],k))
    active = best if estimates[best]>0 else 'off'
    return dict(policy=policy,base=sorted(base),features=x,active=active,
                inactive=[k for k in CHANNELS if k!=active],
                estimates_nano={k:round(v*10**9) for k,v in estimates.items()})


def activate(decision,target):
    """Execute just the selected program. No predicted answer becomes a fact."""
    base = set(decision['base'])
    m = compatible(base,set())
    require(target in PAIRS and m and classify(m,target)=='unknown','Choose an open target')
    active = decision['active']
    if active=='off':
        return dict(target=target,eligible=[],query=None,solvable_worlds=0)
    steps,hints = PROGRAMS[active]
    proposals = generate(steps,base,hints-{target})[0]
    eligible = sorted(q for q in proposals if q!=target and classify(m,q)=='unknown')
    scores = {q:hits(m,target,q) for q in eligible}
    best = max(scores.values(),default=0)
    query = next((q for q in eligible if scores[q]==best),None) if best else None
    return dict(target=target,eligible=eligible,query=query,solvable_worlds=best)


def receipt(memory,decision):
    root = record(dict(memory=digest(json.dumps(memory,sort_keys=True)),seed=digest(SEED),
                       features=list(FEATURES),policy=decision['policy']),'fit',[])
    parents = [root['id']]
    if decision['active']!='off':
        parents.append(LINEAGE[decision['active']]['id'])
    return dict(nodes=list(LINEAGE.values())+[root,record(decision,'select',parents)])


def summarize(rows):
    rand = [Fraction(r['random_exact']) for r in rows]
    delta = [r['solved']-a for r,a in zip(rows,rand)]
    rates = [v/r['world_targets'] for v,r in zip(delta,rows)]
    def fmt(x):
        return round(float(x),6)
    return dict(**{k:sum(r[k] for r in rows) for k in
                   ('cases','world_targets','available_queries','solved')},
                matched_random=fmt(sum(rand)),delta=fmt(sum(delta)),mean=fmt(mean(delta)),
                median=fmt(median(delta)),minimum=fmt(min(delta)),maximum=fmt(max(delta)),
                positive=sum(v>0 for v in delta),ties=delta.count(0),negative=sum(v<0 for v in delta),
                positive_fraction=fmt(sum(v>0 for v in delta)/len(rows)),
                top10_net=fmt(sum(sorted(delta)[-10:])),macro_pp=fmt(100*mean(rates)))


def benchmark():
    train = list(cases())
    test = list(held_out(train))
    training = [evaluate(b,'train') for b in train]
    memory = learn(training)
    decisions = [{p:select(memory,b,p) for p in POLICIES} for b in test]
    testing = []
    for b,choices in zip(test,decisions):
        rows = evaluate(b,'test')
        for p,decision in choices.items():
            active = decision['active']
            source = rows[active] if active!='off' else dict(rows['@all'],available_queries=0,
                        solved=0,random_exact='0',delta=0,delta_rate=0)
            rows['@'+p] = dict(source,method='@'+p)
        testing.append(rows)
    report = dict(seed=digest(SEED),features=list(FEATURES),
                  choices={p:dict(Counter(c[p]['active'] for c in decisions)) for p in POLICIES},
                  switches={p:sum(a[p]['active']!=b[p]['active']
                                  for a,b in zip(decisions,decisions[1:])) for p in POLICIES})
    for label,data in [('train',training),('test',testing)]:
        report[label] = {k:summarize([rows[k] for rows in data]) for k in data[0]}
    return report,training,testing,memory,decisions


def write_outputs(folder,run):
    report,training,testing,memory,decisions = run
    folder.mkdir(parents=True,exist_ok=True)
    for stem,obj in [('results',report),('memory',memory),('decisions',decisions)]:
        (folder/(stem+'023.json')).write_text(json.dumps(obj,indent=2)+'\n',encoding='utf-8')
    with (folder/'bases023.csv').open('w',newline='',encoding='utf-8') as f:
        writer = csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n')
        writer.writeheader()
        for rows in training+testing:
            writer.writerows(rows.values())


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--output',type=Path)
    mode.add_argument('--select',nargs='+')
    p.add_argument('--target')
    p.add_argument('--policy',choices=POLICIES,default='icoer')
    args = p.parse_args()
    if args.target and not args.select:
        p.error('--target needs --select')
    if args.select:
        base = set(args.select)
        if not base<=PAIRS or len(base)!=len(args.select) or not compatible(base,set()):
            p.error('Use distinct consistent ascending pairs')
        memory = read(HERE/'memory023.json')
        try:
            decision = select(memory,base,args.policy)
            proposal = activate(decision,args.target) if args.target else None
        except ValueError as e:
            p.error(str(e))
        result = dict(decision=decision,proposal=proposal,lineage=receipt(memory,decision))
    else:
        run = benchmark()
        if args.output:
            write_outputs(args.output,run)
        result = run[0]
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
