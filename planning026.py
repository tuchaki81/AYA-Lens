"""One-query cascades and comparable cost controls, without hidden-world access."""
from collections import Counter
from itertools import combinations
from math import comb
from statistics import median
from time import perf_counter

from lens import PAIRS
from lens020 import GRAPHS, classify, compatible
from lens022 import generate, hits, cases
from lens023 import PROGRAMS, random_max, held_out
from lens024 import fresh
from lens025 import research, unseen, BASE
from protocol002 import digest, require

ORDERS = {'forward':('22',), 'reverse':('25',), 'union':('25','22'),
          'back_first':('25','22','all'), 'forward_first':('22','25','all'),
          'back_only':('25','all'), 'all':('all',)}


def generate_pool(stage,yes,no,t):
    if stage=='22':
        return set().union(*(generate(code,yes,hints-{t})[0]
                             for code,hints in PROGRAMS.values()))
    if stage=='25':
        return set(research(yes,no,t,2,True)[-1])
    require(stage=='all','Unknown stage')
    return PAIRS


def decide(m,t,scores):
    best = max(scores.values(),default=0)
    q = min((p for p,v in scores.items() if v==best),default=None) if best else None
    return dict(query=q,solved=best,scored=len(scores),worlds=m.bit_count(),
                guaranteed=best==m.bit_count())


def cascade(yes,no,t,order='back_first'):
    m = compatible(yes,no)
    require(m and classify(m,t)=='unknown','Expected an open target')
    scores,trace = {},[]
    for stage in ORDERS[order]:
        pool = generate_pool(stage,yes,no,t)
        added = sorted(q for q in pool-{t}-scores.keys() if classify(m,q)=='unknown')
        scores.update({q:hits(m,t,q) for q in added})
        result = decide(m,t,scores)
        trace.append(dict(stage=stage,added=added,solved=result['solved']))
        if result['guaranteed'] and 'all' in ORDERS[order]:
            break
    return dict(result,trace=trace)


def additional():
    prior = list(cases())
    exclude = {frozenset(s) for s in prior+[BASE]}
    used = {tuple(sorted(b)) for b in list(held_out(prior))+list(fresh())+list(unseen())}
    for graph in sorted(tuple(sorted(g)) for g in GRAPHS):
        choices = (b for b in combinations(graph,5) if b not in used and
                   compatible(b,set()).bit_count()>1 and
                   all(frozenset(s) not in exclude for s in combinations(b,4)))
        choice = min(choices,key=lambda b:digest(['026',*b]))
        used.add(choice)
        yield set(choice)


def tasks(bases):
    for y in bases:
        m = compatible(y,set())
        for t in sorted(PAIRS-y):
            if classify(m,t)=='unknown':
                yield y,t,m


def benchmark(bases):
    bases = list(bases)
    stats = {name:Counter() for name in ORDERS}
    expected = Counter()
    count = worlds = 0
    for yes,t,m in tasks(bases):
        count += 1
        n = m.bit_count()
        worlds += n
        scores = {q:hits(m,t,q) for q in PAIRS-{t} if classify(m,q)=='unknown'}
        f,b = (generate_pool(s,yes,set(),t) & scores.keys() for s in ('22','25'))
        pools = {'22':f,'25':b,'all':set(scores)}
        for name,stages in ORDERS.items():
            seen = set()
            stat = stats[name]
            for stage in stages:
                seen.update(pools[stage])
                best = max((scores[q] for q in seen),default=0)
                if best==n and 'all' in stages:
                    break
            stat['scored'] += len(seen)
            stat['solved'] += best
            stat['ended_'+stage] += 1
            if 'all' not in stages:
                stat['matched_random'] += float(random_max(scores.values(),len(seen)))
        N = len(scores)
        W = sum(v==n for v in scores.values())
        first,joint = len(b),len(b|f)
        def miss(k):
            return comb(N-W,k)/comb(N,k)
        expected['random_batches'] += first+(joint-first)*miss(first)+(N-joint)*miss(joint)
        for label,order in [('back_first',[b,f]),('forward_first',[f,b]),
                            ('back_only',[b]),('random',[])]:
            done = set()
            for pool in order+[set(scores)]:
                new = pool-done
                done.update(new)
                w = sum(scores[q]==n for q in new)
                expected[label] += (len(new)+1)/(w+1) if w else len(new)
                if w:
                    break
    return dict(bases=[sorted(y) for y in bases],tasks=count,worlds=worlds,
                batches={k:{s:round(v,6) for s,v in row.items()} for k,row in stats.items()},
                expected_scores_with_fallback={k:round(v,6) for k,v in expected.items()})


def timing(bases,repeats=3):
    require(type(repeats) is int and 1<=repeats<=30,'Use 1 to 30 repeats')
    work = [(y,t) for y,t,_ in tasks(bases)]
    names = ['all','back_first','forward_first','back_only']
    samples = {name:[] for name in names}
    checks = {}
    for i in range(repeats):
        for name in names[i%4:]+names[:i%4]:
            start = perf_counter()
            rows = [cascade(y,set(),t,name) for y,t in work]
            samples[name].append(round(perf_counter()-start,6))
            checks[name] = dict(scored=sum(r['scored'] for r in rows),
                                solved=sum(r['solved'] for r in rows))
    return {k:dict(seconds=v,median_seconds=median(v),**checks[k]) for k,v in samples.items()}
