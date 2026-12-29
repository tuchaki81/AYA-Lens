"""Separate target-conditioned reconstruction from independent evidence."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

from lens import PAIRS
from lens020 import GRAPHS, MASK, classify, compatible
from lens021 import BASE, LEVEL, flip, route, rgb, recover
from lens022 import cases, pairs, read
from lens023 import held_out
from lens024 import dreams, fresh, options, origins, plan
from metrics002 import affinity, distance
from protocol002 import digest, require, canonical, make

HERE = Path(__file__).parent
ORDER = sorted(PAIRS)


def backward(yes,t,depth):
    """Each goal child uses a previous goal and a target-free sibling."""
    independent = dreams(yes,{t},depth)
    goals = {t:dict(level=0,parents=[])}
    for level in range(1,depth+1):
        siblings = yes | {q for q,r in independent.items() if r['level']<level}
        new = defaultdict(list)
        for goal in sorted(goals):
            for sibling in sorted(siblings):
                q = ''.join(sorted(set(goal)^set(sibling)))
                if q in PAIRS and q not in goals:
                    new[q].append([goal,sibling])
        if not new:
            break
        goals.update({q:dict(level=level,parents=v) for q,v in new.items()})
    return goals,independent


def status(m,t):
    return classify(m,t) if m else 'conflict'


def evidence(event):
    t = event['target']
    yes,no = pairs(event['observed']),pairs(event['absent'])
    require(type(t) is str and t in PAIRS and t not in yes|no,'Withhold the target')
    return yes,no,t,compatible(yes,no)


def research(yes,no,t,depth,screen=False,trees=None):
    """No access to the forgotten observation or original generator."""
    old,_ = origins(yes,set(),set(),t,depth)
    goals,free = backward(yes,t,depth)
    candidates = PAIRS-yes-no-{t}
    reverse = (set(goals)|{flip(t)}) & candidates
    forward = {}
    for idea in sorted(reverse if screen else candidates):
        routes,trial = origins(yes,{idea},set(),t,depth)
        if trees is not None:
            trees[idea] = trial
        new = sorted(set(routes)-set(old))
        if new:
            forward[idea] = new
    return old,free,goals,reverse,forward


def certificate(yes,no,hint):
    """One inclusion-minimal signed support for a forced verdict."""
    pos,neg = set(yes),set(no)
    result = classify(compatible(pos,neg),hint)
    if result=='unknown':
        return None
    for group in (pos,neg):
        for e in sorted(group):
            group.remove(e)
            if classify(compatible(pos,neg),hint)!=result:
                group.add(e)
    return dict(observed=sorted(pos),absent=sorted(neg),verdict=result)


def reconstruct(event,screen=False):
    yes,no,t,m = evidence(event)
    depth = event['depth']
    require(type(depth) is int and 1<=depth<=5,'Use depth 1 through 5')
    if not m:
        return dict(verdict='conflict',worlds=0)
    trees = {}
    old,tree,goals,reverse,forward = research(yes,no,t,depth,screen,trees)
    meeting = sorted(reverse & forward.keys())
    def vector(pool):
        return [int(p in pool) for p in ORDER]
    icoer = affinity(distance(vector(reverse),vector(forward)),12) if reverse and forward and not screen else None
    audit = {}
    for hint in meeting:
        present,absent = m & MASK[hint],m & ~MASK[hint]
        replay = trees[hint]
        audit[hint] = dict(backward_dream=hint in goals,inverse_flip=hint==flip(t),
                           forward_routes=forward[hint],forward_tree=replay,
                           target_conditioned=True,circular_if_used_as_proof=True,
                           certificate=certificate(yes,no,hint),
                           target_free_dream=hint in tree,verified_support=classify(m,hint),
                           if_verified_present=[present.bit_count(),status(present,t)],
                           if_verified_absent=[absent.bit_count(),status(absent,t)])
    return dict(worlds=m.bit_count(),verdict=classify(m,t),prior_routes=old,
                target_certificate=certificate(yes,no,t),
                replay_count=len(reverse if screen else PAIRS-yes-no-{t}),
                independent_tree=tree,goal_tree=goals,reverse=sorted(reverse),
                forward=forward,intersection=meeting,icoer=icoer,audit=audit)


def penalty(row,n):
    a,b = row['branches']
    return row['worst']*abs(a-b)/(n*n)


def balanced(rows,n,weight=1):
    candidates = [r for r in rows if r['gain']>0]
    return max(candidates,key=lambda r:(round(r['gain']-weight*penalty(r,n),12),
                                        -r['total'],-r['worst']),default=None)


def ballot_check(rows,ballots):
    """Score strict majorities by their declared objective. Keep tied winners."""
    require(type(ballots) is dict and set(ballots)<={'coverage','gain','worst'},'Invalid ballots')
    result = {}
    for key,votes in ballots.items():
        require(type(votes) is list and votes and all(q in {r['query'] for r in rows}
                                                     for q in votes),'Invalid vote')
        value = lambda r: r['gain'] if key=='gain' else -r['total' if key=='coverage' else 'worst']
        best = max(map(value,rows))
        winners = sorted(r['query'] for r in rows if value(r)==best)
        top,count = Counter(votes).most_common(1)[0]
        majority = top if 2*count>len(votes) else None
        result[key] = dict(majority=majority,winners=winners,
                           false_consensus=majority not in winners if majority else None)
    return result


def evaluate_risk(event):
    yes,no,t,m = evidence(event)
    if not m or classify(m,t)!='unknown':
        return dict(verdict=status(m,t))
    queries = pairs(event['queries'])
    rows = [r for r in options(m,t) if r['query'] in queries]
    require(rows and len(rows)==len(queries),'Choose open non-target queries')
    n = m.bit_count()
    for r in rows:
        r.update(resolution=(n-r['total'])/n,penalty=penalty(r,n))
    best = balanced(rows,n)
    return dict(worlds=n,choices=rows,balanced=best['query'] if best else None,
                audit=ballot_check(rows,event['ballots']))


def narrate(data,label,parent=None):
    content = dict(language='en',modality='json',context='lens025',text=canonical(data))
    return make(content,label,'workshop','lens025',digest(data),
                parents=[parent] if parent else [],operation='derive' if parent else 'create',
                created_ns='1')


def visit(event,screen=False):
    require(type(screen) is bool,'Invalid mode')
    require(type(event) is dict and set(event)=={'observed','absent','target','depth','risk'}
            and type(event['risk']) is dict and set(event['risk'])==
            {'observed','absent','target','queries','ballots'},'Invalid visit')
    report = reconstruct(event,screen)
    risk = evaluate_risk(event['risk'])
    root = narrate(dict(event=event,screen=screen),'025-input')
    chain = [root]
    for label,data in [('reverse',report.get('goal_tree',{})),('forward',report.get('forward',{})),
                       ('meeting',report),('risk',risk)]:
        chain.append(narrate(dict(summary=digest(json.dumps(data,sort_keys=True))),
                             '025-'+label,chain[-1]['id']))
    return dict(event=event,screen=screen,reconstruction=report,risk=risk,narratons=chain)


def unseen():
    train = list(cases())
    blocked = {frozenset(s) for s in train+[BASE]}
    used = {tuple(sorted(b)) for b in list(held_out(train))+list(fresh())}
    for g in sorted(tuple(sorted(g)) for g in GRAPHS):
        choices = (s for s in combinations(g,5) if s not in used and
                   compatible(s,set()).bit_count()>1 and
                   all(frozenset(b) not in blocked for b in combinations(s,4)))
        b = min(choices,key=lambda s:digest(['025',*s]))
        used.add(b)
        yield set(b)


def benchmark_search(bases):
    stats = Counter()
    for base in bases:
        m = compatible(base,set())
        for t in sorted(PAIRS-base):
            if classify(m,t)!='unknown':
                continue
            routes,_ = origins(base,set(),set(),t,2)
            if not routes:
                continue
            for lost in sorted(base):
                yes = base-{lost}
                if origins(yes,set(),set(),t,2)[0]:
                    continue
                _,_,goals,reverse,forward = research(yes,set(),t,2)
                hit = reverse & forward.keys()
                filtered = research(yes,set(),t,2,True)[-1]
                require(filtered=={q:forward[q] for q in hit},'Screened replay mismatch')
                stats['missed'] += len(set(forward)-hit)
                pool = PAIRS-yes-{t}
                stats['orphans'] += 1
                stats['all_replays'] += len(pool)
                stats['screened_replays'] += len(reverse)
                stats['successful_all'] += len(forward)
                stats['successful_screened'] += len(hit)
                stats['recovered'] += bool(hit)
                stats['alternative'] += bool(hit-{lost})
                stats['original_in_pool'] += lost in hit
                stats['original_unique'] += hit=={lost}
                stats['via_dream_without_flip'] += bool(hit & goals.keys())
                stats['matched_random_success'] += len(reverse)*len(forward)/len(pool)
                stats['random_original_in_pool'] += len(reverse)/len(pool)
                for q in hit:
                    stats[classify(compatible(yes,set()),q)] += 1
    return {k:round(v,6) for k,v in stats.items()}


def benchmark_risk(bases):
    totals = defaultdict(Counter)
    tasks = worlds = 0
    for base in bases:
        m = compatible(base,set())
        n = m.bit_count()
        for t in sorted(PAIRS):
            if classify(m,t)!='unknown':
                continue
            selected,rows = plan(m,t)
            tasks += 1
            worlds += n
            for weight in (0.5,1,2):
                selected['balanced_'+str(weight)] = balanced(rows,n,weight)
            for name,choice in selected.items():
                s = totals[name]
                s['solved'] += n-choice['total'] if choice else 0
                s['worst'] += choice['worst'] if choice else n
                s['gain'] += choice['gain'] if choice else 0
                s['queries'] += int(bool(choice and choice['query']))
    for s in totals.values():
        for k in ('gain','worst'):
            s[k] = round(s[k]/tasks,6)
    return dict(tasks=tasks,worlds=worlds,policies=dict(totals))


def send(pair,depth,outward=False,cut=None):
    """Complementary copies on adjacent Lens 021 paths in either direction."""
    digits = []
    cost = 0
    for digit in pair:
        slot = 9-int(digit)
        payload = rgb(slot)
        layers = range(1,depth) if outward else range(depth-1,0,-1)
        for layer in layers:
            path = route(layer,slot if outward else 9-slot,layer==cut)
            if not path:
                return None,cost
            if outward:
                path.reverse()
            cost += len(path)-1
            slot = recover('???',payload)['address']['vertex']
            payload = rgb(slot)
        digits.append(str(slot if depth%2==0 else 9-slot))
    return ''.join(digits),cost


def roundtrip(depth,cut=None):
    require(2<=depth<=LEVEL,'Invalid depth')
    t,cost = send('47',depth,True,cut)
    if not t:
        return dict(depth=depth,status='unavailable')
    yes = {'13','26','67'}
    goals,_ = backward(yes,t,2)
    matches = []
    for q in sorted(set(goals)-yes-{t}):
        hint,hops = send(q,depth)
        cost += hops
        if origins(yes,{hint},set(),t,2)[0]:
            matches.append(hint)
    return dict(depth=depth,status='delivered',matches=matches,hops=cost)


def benchmark():
    bases = list(unseen())
    return dict(bases=[sorted(b) for b in bases],search=benchmark_search(bases),
                risk=benchmark_risk(bases),scales=[dict(run=roundtrip(d),cut=roundtrip(d,d-1))
                for d in range(2,LEVEL+1)])


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--input',type=Path)
    modes.add_argument('--benchmark',action='store_true')
    modes.add_argument('--verify',type=Path)
    p.add_argument('--screen',action='store_true')
    a = p.parse_args()
    try:
        if a.verify:
            trace = read(a.verify)
            require(json.dumps(visit(trace['event'],trace['screen']),sort_keys=True)==json.dumps(trace,sort_keys=True),
                    'Replay mismatch')
            out = dict(verified=True)
        elif a.benchmark:
            out = benchmark()
        else:
            out = visit(read(a.input or HERE/'visit025.json'),a.screen)
        print(json.dumps(out,indent=2,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        p.error(str(exc))
