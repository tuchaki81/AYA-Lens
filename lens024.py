"""Orphan questions, target risk and conditional regeneration. Offline only."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from math import log2
from pathlib import Path

from lens import PAIRS
from lens012 import paths
from lens020 import GRAPHS, MASK, compatible, classify
from lens021 import BASE, LEVEL, flip, rgb, transfer
from lens022 import cases, pairs, read
from lens023 import held_out
from metrics002 import affinity, distance
from protocol002 import canonical, digest, make, require

HERE = Path(__file__).parent
RULES = ('curiosity','minimax','hybrid','coverage')


def entropy(m,t):
    n = m.bit_count()
    return -sum((v/n)*log2(v/n) for v in
                ((m & MASK[t]).bit_count(),(m & ~MASK[t]).bit_count()) if v)


def options(m,t):
    """Score both possible answers without selecting an actual world."""
    h = entropy(m,t)
    rows = []
    for q in sorted(PAIRS-{t}):
        branches = [m & MASK[q],m & ~MASK[q]]
        if not all(branches):
            continue
        sizes = [b.bit_count() for b in branches]
        open_sizes = [n if classify(b,t)=='unknown' else 0 for n,b in zip(sizes,branches)]
        residual = sum(n*entropy(b,t) for n,b in zip(sizes,branches))/m.bit_count()
        rows.append(dict(query=q,branches=sizes,unresolved=open_sizes,worst=max(open_sizes),
                         total=sum(open_sizes),residual=round(residual,12),
                         gain=round(h-residual,12)))
    return rows


def plan(m,t):
    n = m.bit_count()
    rows = options(m,t)
    idle = dict(query=None,branches=[n],unresolved=[n],worst=n,total=n,
                residual=round(entropy(m,t),12),gain=0)
    if not rows:
        return {k:idle for k in RULES},rows
    greedy = max(rows,key=lambda r:r['gain'])
    risk = lambda r:(r['worst'],r['total'],-r['gain'])
    safe = min(rows,key=risk)
    informative = [r for r in rows if r['gain']>0]
    coverage = min(rows,key=lambda r:r['total'])
    return dict(curiosity=greedy if informative else idle,minimax=safe,
                hybrid=min(informative,key=risk) if informative else idle,
                coverage=coverage if coverage['total']<n else idle),rows


def dreams(seeds,blocked,depth):
    """Rebuild synchronous first-discovery layers with tombstones."""
    live = seeds-blocked
    trace = {}
    for level in range(1,depth+1):
        new = defaultdict(list)
        for a,b in combinations(sorted(live),2):
            q = ''.join(sorted(set(a)^set(b)))
            if q in PAIRS and q not in live and q not in blocked:
                new[q].append([a,b])
        if not new:
            break
        live.update(new)
        trace.update({q:dict(level=level,parents=v) for q,v in new.items()})
    return trace


def origins(yes,ideas,blocked,t,depth):
    tree = dreams(yes|ideas,blocked,depth)
    routes = ['dream:'+a+'+'+b for a,b in tree.get(t,{}).get('parents',[])]
    routes += ['path:'+p for p in paths(yes).get(t,[])]
    if flip(t) in yes|ideas:
        routes.append('flip:'+flip(t))
    return sorted(routes),tree


def similarity(pair,target):
    def vector(p):
        return [int(x in p) for x in '12345678']
    return affinity(distance(vector(pair),vector(target)),12)


def search(yes,no,ideas,blocked,t,depth,history):
    """Enumerate one hypothetical input. Never add it to verified evidence."""
    result = []
    for q in sorted(PAIRS-yes-no-ideas-blocked-{t}):
        routes,_ = origins(yes,ideas|{q},blocked,t,depth)
        if routes:
            result.append(dict(idea=q,routes=routes,new_direct=sorted(set(routes)-history),
                               affinity=round(similarity(q,t),12)))
    return result


def narrate(data,label,parent=None):
    content = dict(language='en',modality='json',context='lens024',text=canonical(data))
    return make(content,label,'workshop','lens024',digest(data),
                parents=[parent] if parent else [],operation='derive' if parent else 'create',
                created_ns='1')


def packet(target):
    return dict(schema='aya-question/024',target=target)


def visit(event,inherited=None,trial=None):
    require(type(event) is dict and set(event)==
            {'target','observed','absent','ideas','depth','prune','forget'},'Invalid visit')
    t,depth = event['target'],event['depth']
    require(type(t) is str and t in PAIRS and type(depth) is int and 1<=depth<=7,
            'Invalid target or depth')
    if inherited is not None:
        require(inherited==packet(t),'Only the matching question may be inherited')
    yes,no,ideas,blocked,forget = (pairs(event[k]) for k in
                                 ('observed','absent','ideas','prune','forget'))
    require(t not in yes|no|ideas|blocked and forget<=yes|no|ideas and not ideas&(yes|no),
            'Target, ideas or removal inconsistent with inputs')
    rows = []
    chain = [narrate(dict(event=event,inherited=inherited),'visit')]
    history = set()
    previous = set()
    stages = [('initial',set()),('pruned',blocked),('forgotten',blocked)]
    if trial is not None:
        stages.append(('trial',blocked))
    for stage,mask in stages:
        if stage=='trial':
            require(trial in [p['idea'] for p in rows[-1].get('proposals',[])],
                    'Expected an offered idea for an unanchored question')
            ideas = ideas|{trial}
        if stage=='forgotten':
            yes,no,ideas = yes-forget,no-forget,ideas-forget
        routes,tree = origins(yes,ideas,mask,t,depth)
        now = set(routes)
        if not now:
            status = 'orphan' if history or inherited else 'unanchored'
        elif stage!='initial' and not previous:
            status = 'regenerated'
        elif any(s.startswith('dream:') for s in history) and not tree.get(t):
            status = 'association_orphan'
        elif history-now:
            status = 'partial'
        else:
            status = 'anchored'
        m = compatible(yes,no)
        row = dict(stage=stage,idea_added=trial if stage=='trial' else None,status=status,routes=routes,tree=tree,
                   lost=sorted(previous-now),first_seen=sorted(now-history),
                   worlds=m.bit_count(),verdict=classify(m,t) if m else 'conflict')
        if m and row['verdict']=='unknown':
            policies,choices = plan(m,t)
            row.update(entropy=round(entropy(m,t),12),policies=policies,
                       generated_queries=sorted(r['query'] for r in choices if r['query'] in tree))
            pool = [r for r in choices if r['query'] in tree and r['gain']>0]
            row['dream_curiosity'] = max(pool,key=lambda r:r['gain'],default=None)
        if m and not routes:
            row['proposals'] = search(yes,no,ideas,mask,t,depth,history)
        chain.append(narrate(dict(stage=stage,report=digest(json.dumps(row,sort_keys=True))),
                             stage,chain[-1]['id']))
        rows.append(row)
        previous = now
        history.update(now)
    return dict(event=event,inherited=inherited,trial=trial,rows=rows,narratons=chain,question=packet(t))


def transport(question,depth,cut=None):
    require(type(question) is dict and type(question.get('target')) is str and
            question['target'] in PAIRS and question==packet(question['target']),
            'Invalid question')
    require(2<=depth<=LEVEL and (cut is None or 1<=cut<depth),'Invalid depth')
    result = []
    cost = 0
    for digit in question['target']:
        slot = 9-int(digit)
        payload = rgb(slot)
        for layer in range(depth-1,0,-1):
            path,r = transfer(layer,9-slot,'???',payload,cut==layer)
            if r['status']!='recovered':
                return dict(status='unavailable')
            cost += len(path)-1
            slot = r['address']['vertex']
            payload = rgb(slot)
        result.append(str(slot if depth%2==0 else 9-slot))
    return dict(status='delivered',question=packet(''.join(result)),hops=cost)


def fresh():
    training = list(cases())
    used = {tuple(sorted(b)) for b in held_out(training)}
    exclude = {frozenset(b) for b in training+[BASE]}
    for g in sorted(tuple(sorted(g)) for g in GRAPHS):
        allowed = (b for b in combinations(g,5) if b not in used and
                   compatible(b,set()).bit_count()>1 and
                   all(frozenset(s) not in exclude for s in combinations(b,4)))
        choice = min(allowed,key=lambda b:digest(['024',*b]))
        used.add(choice)
        yield set(choice)


def compare(bases):
    totals = defaultdict(Counter)
    bases = list(bases)
    tradeoffs = tasks = worlds = 0
    for base in bases:
        m = compatible(base,set())
        n = m.bit_count()
        for t in sorted(PAIRS):
            if classify(m,t)!='unknown':
                continue
            tasks += 1
            worlds += n
            selected,rows = plan(m,t)
            a,b = selected['minimax'],selected['curiosity']
            tradeoffs += a['worst']<b['worst'] and a['gain']<b['gain']
            for name,group in [(k,[v]) for k,v in selected.items()]+[('random',rows or [a])]:
                stats = totals[name]
                for r in group:
                    w = 1/len(group)
                    stats['queries'] += w*int(r['query'] is not None)
                    stats['solved'] += w*(n-r['total'])
                    stats['worst'] += w*r['worst']
                    stats['residual'] += w*r['residual']
                    stats['zero_gain_queries'] += w*int(r['gain']==0 and r['query'] is not None)
    for v in totals.values():
        for k in list(v):
            v[k] = round(v[k]/tasks if k in ('worst','residual') else v[k],6)
    return dict(bases=[sorted(b) for b in bases],tasks=tasks,worlds=worlds,
                tradeoffs=tradeoffs,policies=dict(totals))


def losses(bases):
    """Remove one observed edge. A novel route uses a genuinely different hint."""
    counts = Counter()
    for base in bases:
        m = compatible(base,set())
        for t in sorted(PAIRS-base):
            if classify(m,t)!='unknown':
                continue
            original,_ = origins(base,set(),set(),t,2)
            if not original:
                continue
            for removed in sorted(base):
                counts['trials'] += 1
                remaining = base-{removed}
                routes,_ = origins(remaining,set(),set(),t,2)
                if routes:
                    counts['survived'] += 1
                    continue
                counts['orphan'] += 1
                candidates = search(remaining,set(),set(),set(),t,2,set(original))
                alternatives = [r for r in candidates if r['idea']!=removed and r['new_direct']]
                counts['successful_hints'] += len(alternatives)
                counts['available_hints'] += len(PAIRS-base-{t})
                if any(any(q.startswith('dream:') for q in r['new_direct']) for r in alternatives):
                    counts['alternative_dream'] += 1
                if alternatives:
                    counts['alternative'] += 1
                if any(r['idea']==removed for r in candidates):
                    counts['reintroduce'] += 1
    return dict(counts)


def benchmark():
    q = packet('57')
    return dict(original=compare(cases()),fresh=compare(fresh()),loss=losses(fresh()),
                scales=[dict(depth=d,delivery=transport(q,d),cut=transport(q,d,d-1))
                        for d in range(2,LEVEL+1)])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=HERE/'visit024.json')
    p.add_argument('--orphan',nargs='+')
    p.add_argument('--inherit',type=Path)
    p.add_argument('--try-idea')
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--benchmark',action='store_true')
    modes.add_argument('--export',action='store_true')
    modes.add_argument('--verify',type=Path)
    a = p.parse_args()
    try:
        if a.benchmark:
            result = benchmark()
        elif a.verify:
            b = read(a.verify)
            require(json.dumps(visit(b['event'],b['inherited'],b['trial']),sort_keys=True)==
                    json.dumps(b,sort_keys=True),'Replay mismatch')
            result = dict(verified=True)
        else:
            event = read(a.input)
            if a.orphan:
                event['prune'] = a.orphan
            result = visit(event,read(a.inherit) if a.inherit else None,a.try_idea)
            if a.export:
                result = result['question']
        print(json.dumps(result,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        p.error(str(exc))


if __name__=='__main__':
    main()
