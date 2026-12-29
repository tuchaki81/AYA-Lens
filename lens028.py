"""Behavioral mirror for the public Lens 026 integral question planner."""
import argparse
from collections import Counter
from itertools import combinations
import json
from math import log2

from lens026 import GENERATORS, HERE, parse, stage, visit, read, digest, require
from lens020 import compatible, classify
from lens022 import hits
from planning026 import decide

CONFIGS = tuple(c for n in range(8) for c in combinations(GENERATORS,n))
LIMIT = 12


def normalize(event):
    require(type(event) is dict and set(event) <=
            {'target','observed','verified_additions','absent','ideas'},'Expected a public cube case')
    obs, extra, no, ideas, target, _ = parse(event)
    yes = obs | extra
    m = compatible(yes,no)
    require(m and classify(m,target)=='unknown','Need a consistent case with an open target')
    return dict(observed=sorted(yes), absent=sorted(no), ideas=sorted(ideas), target=target)


def fixtures():
    cases = read(HERE/'results027.json')['cases']
    def item(r):
        return normalize(dict(observed=r['base'],target=r['target']))
    probes = [normalize(read(HERE/name)) for name in ('visit026.json','divergent027.json')]
    for row in cases:
        if item(row) not in probes:
            probes.append(item(row))
        if len(probes)==26:
            break
    held = [item(r) for r in cases[-12:]]
    return probes, held


def predictions(event):
    state = parse(event)
    yes, _, no, _, t, _ = state
    m = compatible(yes,no)
    pools = {i:{q for q in stage(i,state)['proposals']
                if q!=t and classify(m,q)=='unknown'} for i in GENERATORS}
    scores = {q:hits(m,t,q) for q in set.union(*pools.values())}
    return {c:decide(m,t,{q:scores[q] for i in c for q in pools[i]})['query']
            for c in CONFIGS}


def gain(table, live):
    sizes = Counter(table[c] for c in live)
    return round(sum(n/len(live)*log2(len(live)/n) for n in sorted(sizes.values())),12)


def identify(tables, observe, held, adaptive=True, budget=LIMIT):
    """The selector sees candidate predictions. It requests only the selected answer."""
    live = list(CONFIGS)
    remaining = list(range(len(tables)))
    log = []
    for _ in range(min(budget,len(tables))):
        info = {i:gain(tables[i],live) for i in remaining}
        if adaptive and not max(info.values()):
            break
        i = max(remaining,key=info.get) if adaptive else remaining[0]
        remaining.remove(i)
        expected = sorted({tables[i][c] or 'idle' for c in live})
        answer = observe(i)
        before = len(live)
        live = [c for c in live if tables[i][c]==answer]
        log.append(dict(probe=i, predicted=expected, observed=answer, bits=info[i],
                        before=before, remaining=len(live)))
        if len(live)<=1:
            break
    status = ('outside_model' if not live else 'unique' if len(live)==1 else
              'budget' if any(gain(tables[i],live) for i in remaining) else 'indistinguishable')
    forecasts = []
    if live:
        for table in held:
            choices = {table[c] for c in live}
            forecasts.append(dict(unanimous=len(choices)==1,
                                  query=next(iter(choices)) if len(choices)==1 else None))
    return dict(status=status, probes=log, compatible=live, forecasts=forecasts)


def grade(model, actual):
    answers = [a['query']==b for a,b in zip(model['forecasts'],actual) if a['unanimous']]
    return dict(correct=sum(answers),wrong=len(answers)-sum(answers),abstained=len(actual)-len(answers))


def challenge(probes, reserved, live):
    """Plan a new experiment without reading the planner's response or holdout scores."""
    if len(live)<2:
        return None
    used = {digest(x) for x in probes+reserved}
    best = None
    for i, event in enumerate(probes):
        for fact in event['observed']:
            altered = dict(event, observed=sorted(set(event['observed'])-{fact}))
            key = digest(altered)
            if key in used:
                continue
            used.add(key)
            table = predictions(altered)
            info = gain(table,live)
            if info and (not best or info>best['bits']):
                counts = Counter(table[c] or 'idle' for c in live)
                best = dict(parent_probe=i, withheld=fact, case=altered,
                            bits=info, predictions=dict(sorted(counts.items())))
    return best


def audit(extra=(), disabled=()):
    probes, held = fixtures()
    require(len(extra)<=16 and len(set(disabled))==len(disabled)
            and set(disabled)<=set(GENERATORS),'Invalid extension or generator list')
    for item in extra:
        e = normalize(item)
        require(e not in probes+held,'Duplicate probe or reserved case')
        probes.append(e)
    cases = probes + held
    tables = list(map(predictions,cases))
    train, test = tables[:len(probes)],tables[len(probes):]
    full = tuple(GENERATORS)
    active = tuple(i for i in full if i not in disabled)
    measured = {}
    def observe(i):
        if i not in measured:
            if disabled:
                measured[i] = tables[i][active]
            else:
                measured[i] = visit(cases[i])['diagnostic']['plan']['query']
        return measured[i]
    model = identify(train,observe,test)
    proposed = challenge(probes,held,model['compatible'])
    control = identify(train,observe,test,False,len(model['probes']))
    actual = [observe(i) for i in range(len(probes),len(cases))]
    for r in (model,control):
        r['evaluation'] = grade(r,actual)
    # Audit only after both models have frozen their forecasts.
    outputs = [observe(i) for i in range(len(cases))]
    reference = [table[full] for table in tables]
    def changes(c):
        return [i for i,table in enumerate(tables) if table[c]!=outputs[i]]
    delta = {str(i):changes(tuple(j for j in active if i!=j)) for i in active}
    return dict(schema='aya-mirror-028',mode='simulated removal' if disabled else 'integral replay',
                disabled=sorted(disabled), extra=probes[26:], probes=probes, held=held,
                challenge=proposed, adaptive=model, fixed=control, outputs=outputs, unchanged_from_full=sum(
                    a==b for a,b in zip(outputs,reference)), removal_changes=delta,
                equivalent_on_all=[c for c in CONFIGS if not changes(c)])


def history(events):
    require(type(events) is list and 1<=len(events)<=8,'Use one to eight snapshots')
    extra, records = [], []
    for event in events:
        require(type(event) is dict and set(event)=={'add','disabled'}
                and type(event['add']) is list and type(event['disabled']) is list,
                'Invalid snapshot')
        extra.extend(event['add'])
        report = audit(extra,event['disabled'])
        previous = records[-1] if records else None
        record = dict(parent=previous['id'] if previous else None, event=event, report=report)
        if previous:
            prior = previous['report']
            now = dict(zip(map(digest,report['probes']+report['held']),report['outputs']))
            old = dict(zip(map(digest,prior['probes']+prior['held']),prior['outputs']))
            record['comparison'] = dict(shared=len(old), added=len(now)-len(old),
                changed=sum(now[k]!=v for k,v in old.items()),
                compatible_before=len(prior['adaptive']['compatible']),
                compatible_after=len(report['adaptive']['compatible']))
        record['id'] = digest(json.dumps(record,sort_keys=True,allow_nan=False))
        records.append(record)
    return json.loads(json.dumps(records))


def verify(records):
    replay = history([r['event'] for r in records])
    require(json.dumps(records,sort_keys=True)==json.dumps(replay,sort_keys=True),'Replay mismatch')
    return replay


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--verify')
    mode.add_argument('--extend')
    p.add_argument('--case',action='append',default=[])
    p.add_argument('--disable',type=int,nargs='+')
    p.add_argument('--follow',action='store_true')
    p.add_argument('--restore',action='store_true')
    a = p.parse_args()
    try:
        require(not (a.disable and a.restore),'Choose removal or restoration')
        if a.verify:
            require(not (a.case or a.disable or a.restore or a.follow),'Verify an unchanged record')
            result = dict(verified=True,snapshots=len(verify(read(a.verify))))
        else:
            old = verify(read(a.extend)) if a.extend else []
            disabled = a.disable or (old[-1]['report']['disabled'] if old and not a.restore else [])
            event = dict(add=[normalize(read(path)) for path in a.case],disabled=disabled)
            if a.follow:
                require(old and old[-1]['report']['challenge'], 'No pending challenge')
                event['add'].append(old[-1]['report']['challenge']['case'])
            result = history([r['event'] for r in old]+[event])
        print(json.dumps(result,indent=2,allow_nan=False))
    except (TypeError,KeyError,ValueError,OSError) as e:
        p.error(str(e))


if __name__=='__main__':
    main()
