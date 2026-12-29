"""Lens 020. Independent traces of question generation and graph reconstruction."""
import argparse
import json
from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations
from pathlib import Path

from lens import PAIRS
from lens010 import imagine
from lens012 import paths
from lens018 import models, solve
from lens019 import inspect
from nucleo013 import G, J, W, LEVEL, RINGS
from protocol002 import canonical, digest, loads, make, validate

DEFAULT = Path(__file__).with_name('visits020.json')
GRAPHS = tuple(row[3] for row in models(8,'36'))
ALL = (1<<len(GRAPHS))-1
MASK = {p:sum(1<<i for i,g in enumerate(GRAPHS) if p in g) for p in PAIRS}


def compatible(yes,no):
    m = ALL
    for p in yes:
        m &= MASK[p]
    for p in no:
        m &= ~MASK[p]
    return m


def classify(m,p):
    if not m:
        raise ValueError('Inconsistent facts')
    return 'yes' if m & MASK[p]==m else 'no' if not m & MASK[p] else 'unknown'


def exclusive(m):
    """Nontrivial triples sharing a vertex, each member possible on its own."""
    out = []
    for v in '12345678':
        candidates = sorted(p for p in PAIRS if v in p and classify(m,p)=='unknown')
        for a,b,c in combinations(candidates,3):
            x,y,z = (m & MASK[p] for p in (a,b,c))
            if x|y|z==m and not (x&y or x&z or y&z):
                out.append([a,b,c])
    return out


def origins(yes,ideas,depth):
    return imagine(yes|ideas,depth),paths(yes)


def trace(yes,no,ideas,depth,target,history):
    m = compatible(yes,no)
    dreams,routes = origins(yes,ideas,depth)
    for p in sorted(set(dreams)|set(routes)):
        h = history.setdefault(p,dict(parents=[],paths=[]))
        for label,values in [('parents',dreams.get(p,{}).get('parents',[])),('paths',routes.get(p,[]))]:
            for value in values:
                if value not in h[label]:
                    h[label].append(value)
    questions = {}
    for p,h in sorted(history.items()):
        discarded = [[a,b] for a,b in h['parents'] if 'no' in (classify(m,a),classify(m,b))]
        questions[p] = dict(verdict=classify(m,p),refuted_routes=discarded,
                            residual=bool(discarded),all_associations_refuted=bool(discarded)
                            and len(discarded)==len(h['parents']),paths=list(h['paths']),
                            parents=list(h['parents']))
    blocks = {key:[p for p,h in questions.items() if h['residual'] and h['verdict']==key]
              for key in ('yes','no','unknown')}
    exact = solve(dict(shape='cube',poles='36',observed=sorted(yes),
                       absent=sorted(no),target=target))
    return dict(worlds=m.bit_count(),support=(m & MASK[target]).bit_count(),
                verdict=classify(m,target),matching=exact,exclusive=exclusive(m),
                generated=questions,residual_by_verdict=blocks,
                dream_graph=dreams,geometry=routes)


def facts(yes,no):
    return ['+'+p for p in sorted(yes)]+['-'+p for p in sorted(no)]


def split_facts(records):
    return tuple({p[1:] for p in records if p[0]==s} for s in '+-')


def loss_audit(yes,no,ideas,depth,target):
    """Forget in isolated copies. Never feed the answer or lineage into the rebuild."""
    current = compatible(yes,no)
    original = classify(current,target)
    candidates = [f for f in facts(yes,no) if f[1:]!=target]
    if len(candidates)>14:
        raise ValueError('Exhaustive loss audit supports at most 14 non-target facts')
    counts = Counter()
    cross = Counter()
    def regenerate(y,z):
        d,r = origins(y,ideas-{target},depth)
        return dict(verdict=classify(compatible(y,z),target),
                    dreamed=target in d,geometric=target in r)

    certificates = []
    for n in range(len(candidates)+1):
        for subset in combinations(candidates,n):
            kept = set(subset)
            y,z = split_facts(kept)
            result = classify(compatible(y,z),target)
            counts[result] += 1
            fresh = regenerate(y,z)
            generated = fresh['dreamed'] or fresh['geometric']
            cross[('generated_' if generated else 'unproposed_')+result] += 1
            if result==original and result!='unknown' and not any(c<=kept for c in certificates):
                certificates.append(kept)
    single = {}
    for fact in candidates:
        y,z = split_facts(set(candidates)-{fact})
        single[fact] = regenerate(y,z)
    rebuilds = []
    seeds = sorted(ideas-{target}-yes)
    if len(seeds)>10:
        raise ValueError('Use up to ten distinct non-target ideas')
    y,z = split_facts(candidates)
    for size in range(len(seeds)+1):
        for kept in combinations(seeds,size):
            dreams,routes = origins(y,set(kept),depth)
            rebuilds.append(dict(ideas=list(kept),dream_level=dreams.get(target,{}).get('level'),
                                 parents=dreams.get(target,{}).get('parents',[]),
                                 paths=routes.get(target,[])))
    return dict(original=original,without_direct_target=classify(compatible(y,z),target),
                counts=dict(counts),generation_by_verdict=dict(cross),minimal_certificates=[sorted(c) for c in certificates],
                remove_one=single,rebuild_without_archive=rebuilds)


def replay(config):
    config = {'depth':2,**config}
    if set(config)!={"target","depth","visits"}:
        raise ValueError("Unexpected configuration fields")
    target,depth = config['target'],config.get('depth',2)
    visits = config['visits']
    if target not in PAIRS or type(depth)!=int or not 1<=depth<=7 or not isinstance(visits,list) or not visits:
        raise ValueError('Check target, depth or visits')
    yes,no,ideas,history = set(),set(),set(),{}
    rows,events,previous = [],[],{}
    for i,event in enumerate(visits,1):
        if type(event)!=dict or set(event)-{'observed','absent','ideas'}:
            raise ValueError('Unknown visit fields')
        if any(type(x)!=list or not set(x)<=PAIRS for x in event.values()):
            raise ValueError('Use lists of ascending pairs')
        y,z,h = (old|set(event.get(key,[])) for old,key in
                 [(yes,'observed'),(no,'absent'),(ideas,'ideas')])
        audit = inspect(y,z,h,target)
        row = dict(step=i,input=event,audit=audit)
        if audit['status']=='consistent':
            yes,no,ideas = y,z,h
            row.update(trace(y,z,h,depth,target,history))
            row['loss'] = loss_audit(y,z,h,depth,target)
            row['retained_after_origin_erasure'] = dict(
                archived_questions=sorted(history),
                after_deleting_all_question_records=sorted(set(row['geometry'])|set(row['dream_graph'])),
                after_deleting_ideas_and_records=sorted(set(paths(y))|set(imagine(y,depth))))
            row['reactivated'] = sorted(p for p,v in row['generated'].items()
                                        if p in previous and previous[p]!=v)
            previous = row['generated']
        parents = [events[-1]['id']] if events else []
        content = dict(language='en',modality='json',context='lens020',
                       text=canonical(dict(target=target,depth=depth,step=i,event=event,
                                           status=audit['status'],report=digest(row))))
        events.append(make(content,str(i),'workshop','lens020',digest(config),
                           parents=parents,operation='derive' if parents else 'create',created_ns=str(i)))
        rows.append(row)
    return dict(target=target,depth=depth,steps=rows,narratons=events)


def verify(report):
    events = report['narratons']
    for event in events:
        validate(event)
    config = dict(target=report['target'],depth=report['depth'],
                  visits=[row['input'] for row in report['steps']])
    # Normalize the optional depth before comparing deterministic seeds.
    return report==replay(config)


@lru_cache(None)
def cycle_family():
    family = {}
    for perm in permutations(range(1,6)):
        r = (0,)+perm
        links = frozenset(tuple(sorted((a,b))) for a,b in zip(r,r[1:]+r[:1]))
        family[links] = {tuple(sorted((r[i],r[i+3]))) for i in range(3)}
    return family


@lru_cache(None)
def projection_test(links):
    family = cycle_family()
    if links not in family:
        raise ValueError('Projection is not a six-cycle')
    counts = {}
    for k in (1,2,3):
        stats = Counter()
        for erased in combinations(sorted(links),k):
            known = links-set(erased)
            worlds = [g for g in family if known<=g]
            common = set.intersection(*(set(g) for g in worlds))
            opposites = set.intersection(*(family[g] for g in worlds))
            stats.update(trials=1,unique_graph=int(len(worlds)==1),
                         all_opposites=int(len(opposites)==3),
                         restored_edges=len(common-known),removed_edges=k)
        counts[str(k)] = dict(stats)
    return counts


def multiscale():
    layers = []
    for s in range(LEVEL+1):
        totals = {str(k):Counter() for k in (1,2,3)}
        tested,skipped = [],[]
        for name,r in RINGS.items():
            neighbors = {u:{v for v in r if v+62*s in G[u+62*s]} for u in r}
            if any(len(x)!=2 for x in neighbors.values()):
                skipped.append(name)
                continue
            for label,group in [('J',J),('W',W)]:
                nodes = sorted(set(r)&set(group))
                links = frozenset((i,j) for i,j in combinations(range(len(nodes)),2)
                                   if neighbors[nodes[i]]&neighbors[nodes[j]])
                for k,stats in projection_test(links).items():
                    totals[k].update(stats)
                tested.append(name+'-'+label)
        layers.append(dict(layer=s,projections=tested,skipped_rings=skipped,loss=totals))
    return layers


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--events',type=Path)
    group.add_argument('--verify',type=Path)
    group.add_argument('--scales',action='store_true')
    a = p.parse_args()
    try:
        if a.verify:
            if not verify(loads(a.verify.read_text())):
                raise ValueError('Replay mismatch')
            data = {'verified':True}
        elif a.scales:
            data = multiscale()
        else:
            data = replay(loads((a.events or DEFAULT).read_text()))
        print(json.dumps(data,indent=2,allow_nan=False))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))
