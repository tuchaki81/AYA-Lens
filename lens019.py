"""Topological dissonance and functional redistribution in the Lens 015 workshop."""
import argparse
import json
from functools import lru_cache
from itertools import combinations
from math import comb, log2
from pathlib import Path

from lens import PAIRS, classify, edge
from lens010 import BASE
from lens012 import TICKS
from lens015 import GATES, WORLDS, choose, experiment, proposals, split
from lens018 import models, solve
from metrics002 import affinity, distance

TARGETS = sorted(t for t in PAIRS if classify(WORLDS,t)=='unknown')
# Information, novelty, prospective dissonance, profile affinity, transport penalty.
POLICIES = dict(lexical=(0,0,0,0,0), information=(1,0,0,0,0),
                novelty=(0,1,0,0,0), dissonance=(0,0,1,0,0),
                icoer=(0,0,0,1,0), avoid_affinity=(0,0,0,-1,0),
                transport=(0,0,0,0,1), combined=(1,1,1,1,1))


def odds(edges, proposed=None):
    """One shortest simple odd cycle, optionally required to contain a new edge."""
    if proposed in edges:
        return []
    best = []
    for pair in ([proposed] if proposed else sorted(edges)):
        start,end = pair
        paths = [start]
        for path in paths:
            if best and len(path)>=len(best):
                continue
            for v in '12345678':
                e = edge(path[-1],v)
                if v in path or e==pair or e not in edges:
                    continue
                if v!=end:
                    paths.append(path+v)
                elif len(path)%2==0:
                    seq = path+v+start
                    cycle = [edge(a,b) for a,b in zip(seq,seq[1:])]
                    if not best or len(cycle)<len(best):
                        best = cycle
        if len(best)==3:
            break
    return best


def explain(edges,ideas,proposed=None):
    cycle = odds(edges,proposed)
    return [dict(pair=e,origin='proposal' if e==proposed else
                 'idea' if e in ideas else 'observed') for e in cycle]


def conflict_core(yes,no):
    """One inclusion-minimal obstruction, relative to the fixed poles."""
    core = sorted([(e,True) for e in yes]+[(e,False) for e in no])
    for item in core.copy():
        rest = [r for r in core if r!=item]
        if not any(all((e in g)==flag for e,flag in rest) for _,_,_,g in models(8,'36')):
            core = rest
    return [dict(pair=e,present=flag) for e,flag in core]


def inspect(observed,absent,ideas,proposed):
    yes,no,h = map(set,(observed,absent,ideas))
    if not (yes|no|h|{proposed})<=PAIRS:
        raise ValueError('Expected ascending pairs on vertices 1–8')
    h -= yes
    graphs = [g for _,_,_,g in models(8,'36') if yes<=g and not no&g]
    joint = [g for g in graphs if h<=g]
    out = dict(observed=sorted(yes),absent=sorted(no),ideas=sorted(h),proposal=proposed,
               verified_worlds=len(graphs),joint_hypothetical_worlds=len(joint),
               verified_cycle=explain(yes,set()),prior_cycle=explain(yes|h,h),
               new_verified_cycle_if_present=explain(yes,set(),proposed),
               new_joint_cycle_if_present=explain(yes|h,h,proposed),
               refuted_ideas=sorted(e for e in h if graphs and all(e not in g for g in graphs)),
               idea_support={e:sum(e in g for g in graphs) for e in sorted(h)})
    if not graphs:
        return dict(out,status='conflict',verdict=None,core=conflict_core(yes,no))
    if not joint:
        out['hypothetical_core'] = conflict_core(yes|h,no)
    result = solve(dict(shape='cube',poles='36',observed=sorted(yes),
                        absent=sorted(no),target=proposed))
    return dict(out,status='consistent',verdict=result['verdict'],
                antipodes=result['forced_antipodes'],witnesses=result['witnesses'])


def pool_of(inputs,mask):
    return frozenset().union(*(inputs[k] for j,k in enumerate(GATES) if mask>>j&1))


@lru_cache(None)
def coverage(pool):
    return sum(choose(WORLDS,t,pool,2)[0] for t in TARGETS)


def distribution(inputs):
    n = len(GATES)
    full = (1<<n)-1
    value = [coverage(pool_of(inputs,i)) for i in range(full+1)]
    channels,interactions = {},{}
    for j,k in enumerate(GATES):
        bit = 1<<j
        phi = sum((value[i|bit]-v)/(n*comb(n-1,i.bit_count()))
                  for i,v in enumerate(value) if not i&bit)
        channels[k] = dict(alone=value[bit],loss_if_removed=value[full]-value[full^bit],
                           shapley=round(phi,6))
        for b in range(j+1,n):
            other = 1<<b
            effect = sum((value[i|bit|other]-value[i|bit]-value[i|other]+v)/
                         ((n-1)*comb(n-2,i.bit_count()))
                         for i,v in enumerate(value) if not i&(bit|other))
            interactions[k+'+'+GATES[b]] = round(effect,6)
    for j,b in combinations(range(n),2):
        pair = GATES[j]+'+'+GATES[b]
        a,d = 1<<j,1<<b
        effects = [value[i|a|d]-value[i|a]-value[i|d]+v
                   for i,v in enumerate(value) if not i&(a|d)]
        interactions[pair] = dict(mean=interactions[pair],min_effect=min(effects),
                                  max_effect=max(effects),positive=sum(v>0 for v in effects),
                                  negative=sum(v<0 for v in effects))
    return dict(solved=value[full],channels=channels,interactions=interactions,
                coverage_by_mask=value,pools={k:sorted(v) for k,v in inputs.items()})


def entropy(gs,target):
    return -sum(len(part)/len(gs)*log2(len(part)/len(gs))
                for part in split(gs,target) if part)


def features(gs,t,e,novel,dissonant):
    branches = split(gs,e)
    gain = entropy(gs,t)-sum(len(b)*entropy(b,t)/len(gs) for b in branches if b)
    def profile(x):
        return [1 if x in g else -1 for g in gs]
    similarity = affinity(distance(profile(e),profile(t)),12)
    return (gain,int(e in novel),int(e in dissonant),similarity,-TICKS[e]/max(TICKS.values()))


def policy(gs,target,pool,novel,dissonant,weights):
    """Optimize coverage and query count first. Apply scores only to tied plans."""
    @lru_cache(None)
    def walk(worlds,budget):
        solved,cost,first = choose(worlds,target,pool,budget)
        if first is None:
            return solved,cost,0,0.0,None
        best = None
        for e in sorted(pool-{target}):
            parts = split(worlds,e)
            if not all(parts):
                continue
            a,b = [walk(part,budget-1) for part in parts]
            if (a[0]+b[0],len(worlds)+a[1]+b[1])!=(solved,cost):
                continue
            score = sum(w*x for w,x in zip(weights,features(worlds,target,e,novel,dissonant)))
            total = score*len(worlds)+a[3]+b[3]
            if best is None or total>best[3]+1e-12:
                best = solved,cost,TICKS[e]*len(worlds)+a[2]+b[2],total,e
        return best
    return walk(gs,2)


def routing(state,target,weights):
    inputs = proposals(state)
    pool = frozenset().union(*inputs.values())
    yes,no = set(state['observed']),set(state['absent'])
    gs = tuple(g for g in WORLDS if yes<=g and not no&g)
    joint = yes|inputs['ideas']
    flagged = {e for e in pool if odds(joint,e)}
    old = state['control']['lineage']
    novel = {e for e in pool if e not in old or old[e]['first']==state['visit']}
    solved,queries,ticks,score,query = policy(gs,target,pool,novel,flagged,weights)
    return dict(target=target,verdict=classify(gs,target),worlds=len(gs),solved=solved,
                queries=queries,ticks=ticks,score=round(score,8),next_pair=query)


def session(events):
    if not isinstance(events,list) or not events:
        raise ValueError('Use a nonempty array of visits')
    state = {}
    history = []
    for event in events:
        if type(event) is not dict or set(event)-{'ideas','observed','absent','target','policy','probe'}:
            raise ValueError('Unknown event fields')
        yes = set(state.get('observed',BASE))|set(event.get('observed',[]))
        no = set(state.get('absent',[]))|set(event.get('absent',[]))
        h = set(state.get('control',{}).get('origins',{}))|set(event.get('ideas',[]))
        t = event.get('target','57')
        audit = inspect(yes,no,h,t)
        if audit['status']=='conflict':
            history.append(dict(rejected=event,audit=audit))
            continue
        state = experiment(state,{},ideas=event.get('ideas',[]),observed=sorted(yes),
                           absent=sorted(no),target=t,phase=2)
        strategy = event.get('policy','lexical')
        plan = routing(state,t,POLICIES[strategy])
        probe = event.get('probe') or plan['next_pair'] or t
        survivors = {}
        for e,r in state['control']['lineage'].items():
            if r['refuted_parents']:
                verdict = inspect(yes,no,h,e)['verdict']
                survivors[e] = dict(parents=r['parents'],refuted=r['refuted_parents'],
                                    verdict=verdict,still_open=verdict=='unknown')
        history.append(dict(visit=state['visit'],policy=strategy,plan=plan,
                            audit=inspect(yes,no,h,probe),lineage=survivors,
                            target_audit=audit if t!=probe else None))
    return history


def benchmark():
    def step(old,ideas):
        return experiment(old,{},ideas=ideas,phase=2,target='57')
    first = step({},['12','23'])
    states = dict(fresh=first,fresh25=step({},['12','23','25']),
                  return_only=step(first,[]),return25=step(first,['25']))
    reports = {}
    for key,s in states.items():
        r = distribution(proposals(s))
        plans = {}
        for name,w in POLICIES.items():
            decisions = [routing(s,t,w) for t in TARGETS]
            totals = {k:sum(d[k] for d in decisions) for k in ('solved','queries','ticks')}
            plans[name] = dict(totals,first=[d['next_pair'] for d in decisions])
        reports[key] = dict(r,policies=plans)
    pool = pool_of(proposals(first),63)
    filters = {}
    for ideas in ([],['12'],['23'],['12','23']):
        edges = set(BASE)|set(ideas)
        kept = frozenset(p for p in pool if not odds(edges|{p}))
        filters[','.join(ideas) or 'none'] = dict(retained=len(kept),solved=coverage(kept))
    effects = {}
    for k in GATES:
        a,b,c,d = [reports[key]['channels'][k]['shapley'] for key in
                   ('fresh','fresh25','return_only','return25')]
        effects[k] = dict(history_only=round(c-a,6),idea_only=round(b-a,6),
                          interaction=round(d-b-c+a,6))
    return dict(targets=TARGETS,gates=list(GATES),weights={k:list(v) for k,v in POLICIES.items()},conditions=reports,
                shapley_contrasts=effects,
                naive_veto=filters,example=session(DEMO))


DEMO = [dict(ideas=['12','23'],probe='25'),dict(absent=['12'],probe='25'),
        dict(observed=['12']),dict(ideas=['25'],policy='transport')]


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--events',type=Path)
    p.add_argument('--benchmark',action='store_true')
    a = p.parse_args()
    try:
        if a.events and a.benchmark:
            p.error('Choose a visit sequence or the benchmark')
        data = benchmark() if a.benchmark else session(json.loads(a.events.read_text()) if a.events else DEMO)
        print(json.dumps(data,indent=2,allow_nan=False))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.error(str(exc))
