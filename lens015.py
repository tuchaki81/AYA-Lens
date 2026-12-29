"""AYA Lens 015. Open, evidence-preserving orchestration."""
import argparse
import json
import sqlite3
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from channel003 import channel
from lens import PAIRS, classify
from lens003 import pack, unpack
from lens011 import WORLDS, contributions, plan, split
from lens014 import experiment
from metrics002 import affinity, distance
from protocol002 import digest, make, validate

GATES = ('ideas', 'dreams', 'geometry', 'nucleus', 'color', 'recall')


def proposals(state):
    c, b = state['control'], state['chromatic']
    n = c['nucleus']
    return dict(ideas=set(c['origins']), dreams=set(c['dreams']),
                geometry=set(c['open_geometry']), nucleus=set(n['parents']),
                color=set(b['parents']) | set(b['suggested']),
                recall=set(n['recall']) | set(b['recall']) | set(c['reactivated']))


@lru_cache(maxsize=8192)
def choose(gs, target, pool, budget):
    """Maximize solved worlds, minimize queries, then use lexical order."""
    if classify(gs, target) != 'unknown':
        return len(gs), 0, None
    best = (0, 0, None)
    if budget:
        for edge in sorted(pool - {target}):
            branches = split(gs, edge)
            if not all(branches):
                continue
            a, b = (choose(g, target, pool, budget-1) for g in branches)
            hits, cost = a[0]+b[0], len(gs)+a[1]+b[1]
            if (hits, -cost) > (best[0], -best[1]):
                best = hits, cost, edge
    return best


def diagnose(state, off=(), verdict=None, confidence=None):
    c = state['control']
    target = c['target']
    gs = tuple(g for g in WORLDS if set(state['observed']) <= g and not set(state['absent']) & g)
    if not gs or set(off)-set(GATES):
        raise ValueError('Invalid evidence or gate')
    actual = classify(gs, target)
    open_pairs = {p for p in PAIRS-{target} if classify(gs, p) == 'unknown'}
    active = {k: v & open_pairs for k, v in proposals(state).items() if k not in off}
    pool = frozenset().union(*active.values())

    def evaluate(options):
        hits, cost, edge = choose(gs, target, options, 2)
        return dict(solved=hits, queries=cost, next_pair=edge)

    joint = evaluate(pool)
    effects = {}
    for k, v in active.items():
        rest = frozenset().union(*(a for b, a in active.items() if b != k))
        without = evaluate(rest)
        effects[k] = dict(candidates=sorted(v), unique=sorted(v-rest),
                          alone=evaluate(frozenset(v)), without=without,
                          extra_solved=joint['solved']-without['solved'],
                          query_delta=joint['queries']-without['queries'])
    vectors = {k: [int(p in v) for p in sorted(PAIRS)] for k,v in active.items() if v}
    overlap = {a+'+'+b: affinity(distance(vectors[a], vectors[b]), 12)
               for a,b in combinations(vectors, 2)}
    score = None
    if verdict is not None or confidence is not None:
        if verdict not in ('yes','no','unknown') or type(confidence) not in (int,float) or not 0 <= confidence <= 1:
            raise ValueError('Supply a verdict and confidence in [0,1]')
        score = dict(verdict=verdict, confidence=confidence, correct=actual == verdict,
                     brier=(confidence-int(actual == verdict))**2,
                     overclaim=actual == 'unknown' and verdict != actual,
                     underclaim=verdict == 'unknown' and verdict != actual)
    return dict(target=target, verdict=actual, worlds=len(gs), joint=joint,
                unrestricted=evaluate(frozenset(PAIRS)), contributors=effects,
                proposed_by=[k for k,v in active.items() if joint['next_pair'] in v],
                icoer_affinity=overlap, participant=score)


def visit(memory=None, sources=None, off=(), verdict=None, confidence=None, **options):
    if memory:
        Path(memory).parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(memory or ':memory:')
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS aya015 (visit INTEGER PRIMARY KEY, event TEXT)')
            last = db.execute('SELECT event FROM aya015 ORDER BY visit DESC LIMIT 1').fetchone()
            parent = validate(json.loads(last[0])) if last else None
            previous = json.loads(parent['body']['content']['text']) if parent else {}
            options.setdefault('target','57')
            options.setdefault('phase',2)
            state = experiment(previous.get('state',{}), sources or {}, **options)
            report = dict(state=state, diagnostic=diagnose(state, off, verdict, confidence),
                          disabled=sorted(set(off)))
            content = dict(language='en', modality='json', context='lens015',
                           text=json.dumps(report,sort_keys=True,allow_nan=False))
            event = make(content,str(state['visit']),'workshop','lens015',digest({'visit':state['visit']}),
                         parents=[parent['id']] if parent else [], operation='derive' if parent else 'create')
            db.execute('INSERT INTO aya015 VALUES (?,?)',(state['visit'],json.dumps(event)))
            return dict(report, event_id=event['id'], parents=event['body']['parents'])
    finally:
        db.close()


@lru_cache(maxsize=128)
def delivery(edge, truth):
    received, _ = channel(pack(edge, truth), 15000+int(edge), (), 'mixed')
    return unpack(received) == [edge, truth]


def simulate(target, world, pool, routed):
    gs, queries, lost = WORLDS, [], 0
    for budget in (2,1):
        edge = (plan(gs,target,budget) if pool is None else choose(gs,target,pool,budget))[2]
        if edge is None:
            break
        queries.append(edge)
        truth = edge in world
        if routed and not delivery(edge, truth):
            lost += 1
            break
        gs = split(gs, edge)[0 if truth else 1]
    result = classify(gs, target)
    return dict(solved=result != 'unknown', queries=queries, lost=lost,
                wrong=result != 'unknown' and (result == 'yes') != (target in world))


def benchmark(warm=False):
    first = experiment({}, {}, ideas=['12','23'], phase=2, target='57')
    if warm:
        first = experiment(first, {}, ideas=['25'], phase=2, target='57')
    pools = proposals(first)
    cases = [(p,g) for p in sorted(PAIRS) if classify(WORLDS,p)=='unknown' for g in WORLDS]
    arms = {'014_unrestricted':None, '015':frozenset().union(*pools.values())}
    for k,v in pools.items():
        arms['without_'+k] = frozenset().union(*(a for b,a in pools.items() if b != k))
        arms['only_'+k] = frozenset(v)
    rows = {}
    for mode in ('direct','mixed'):
        runs = {k:[simulate(p,g,v,mode=='mixed') for p,g in cases] for k,v in arms.items()}
        for name, results in runs.items():
            pairs = list(zip(results,runs['015']))
            rows.setdefault(mode,{})[name] = dict(
                solved=sum(r['solved'] for r in results), wrong=sum(r['wrong'] for r in results),
                queries=sum(len(r['queries']) for r in results), lost=sum(r['lost'] for r in results),
                gains_vs_joint=sum(a['solved'] and not b['solved'] for a,b in pairs),
                losses_vs_joint=sum(b['solved'] and not a['solved'] for a,b in pairs),
                changed_paths=sum(a['queries'] != b['queries'] for a,b in pairs))
    return dict(cases=len(cases), pools={k:sorted(v) for k,v in pools.items()}, results=rows)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmark',action='store_true')
    p.add_argument('--memory')
    p.add_argument('--memorial',action='store_true')
    p.add_argument('--off',nargs='+',choices=GATES,default=[])
    p.add_argument('--verdict',choices=['yes','no','unknown'])
    p.add_argument('--confidence',type=float)
    p.add_argument('--phase',type=int,default=2)
    p.add_argument('--channels',default='RGB')
    p.add_argument('--target',default='57')
    p.add_argument('--ideas',nargs='*')
    for key in ('observed','absent'):
        p.add_argument('--'+key,nargs='+',default=[])
    args = vars(p.parse_args())
    try:
        if args.pop('benchmark'):
            import sys
            if len(sys.argv) != 2:
                p.error('Run the fixed benchmark alone')
            result = dict(first=benchmark(), return_visit=benchmark(True))
        else:
            feed = args.pop('memorial')
            src, records = contributions() if feed else ({},{})
            if args['ideas'] is None:
                args['ideas'] = [] if feed or args['memory'] else ['12','23']
            result = visit(sources=src,records=records,**args)
        print(json.dumps(result,indent=2,sort_keys=True,allow_nan=False))
    except (ValueError, OSError, sqlite3.Error) as exc:
        p.error('Check the evidence, options, memory and feed. '+str(exc))
