"""AYA Lens 026. Shared open visit, optional modules and unchanged native entry points."""
import argparse
from importlib import import_module
import json
from pathlib import Path
import subprocess
import sys

from lens import PAIRS, WORLD
from lens020 import classify, compatible
from lens022 import read, pairs, hits
from lens023 import PROGRAMS
from planning026 import additional, benchmark, cascade, decide, timing, unseen
from protocol002 import canonical, digest, make, require

HERE = Path(__file__).parent
GROUPS = [('perception',3),('cooperation',8),('inquiry',12),('geometry',15),
          ('memory',18),('regeneration',22),('reflection',25)]
ALL = tuple(range(1,26))


def module(i):
    require(type(i) is int and i in ALL,'Expected a lens from 1 through 25')
    return 'lens' if i==1 else f'lens{i:03}'


def catalog():
    return [dict(id=i,group=next(name for name,end in GROUPS if i<=end),
                 script=module(i)+'.py',study={1:'HISTORICO-001-008.md',9:'TRAVESSIA-009.md'}
                 .get(i,f'AYA-LENS-{i:03}.md')) for i in ALL]


def parse(event):
    fields = {'target','observed','absent','verified_additions','ideas','answers','previous'}
    require(type(event) is dict and 'target' in event and 'observed' in event
            and set(event)<=fields,'Invalid input fields')
    obs,extra,no,ideas = (pairs(event.get(k,[])) for k in
                          ('observed','verified_additions','absent','ideas'))
    t = event['target']
    require(type(t) is str and t in PAIRS and t not in obs|extra|no|ideas,
            'Target must be withheld')
    if 'previous' in event:
        prev = event['previous']
        require(type(prev) is dict and set(prev)=={'parent','query','reply'}
                and type(prev['parent']) is str and len(prev['parent'])==64
                and prev['reply'] in ('yes','no','idea') and prev['query'] in
                {'yes':obs,'no':no,'idea':ideas}[prev['reply']],'Invalid return link')
    answers = event.get('answers',{})
    require(type(answers) is dict and set(answers)<={'before','after'},'Invalid answer block')
    for a in answers.values():
        require(type(a) is dict and set(a)=={'verdict','confidence'}
                and a['verdict'] in ('yes','no','unknown')
                and type(a['confidence']) in (float,int) and 0<=a['confidence']<=1,
                'Invalid participant answer')
    return obs,extra,no,ideas,t,answers


def renamed(item):
    def swap(pair):
        return ''.join(sorted(pair.translate(str.maketrans('34','43'))))
    return dict(shape='cube',observed=sorted(map(swap,item['observed'])),
                poles=swap(item['poles']),target=swap(item['target']))


def stage(i,state):
    """One scoped operation from each edition. All stage outputs are read-only advice."""
    lib = import_module(module(i))
    obs,extra,no,ideas,t,answers = state
    yes = obs|extra
    m = compatible(yes,no)
    gs = tuple(g for g in WORLD if yes<=g and not no&g)
    q = dict(shape='cube',observed=sorted(yes),target=t,poles='36')
    seeds = yes|ideas
    fact = min(extra or yes,default=None)
    if i==1:
        return dict(verdict=lib.classify(gs,t),nodes=len(lib.network()))
    if i==2:
        data = read(HERE/'dcd002.json')
        return dict(transmitted={p:lib.transport(data,j%6,p,p in yes,2600+j)
                                 for j,p in enumerate(sorted(yes|no))})
    if i==3:
        return dict(decoded=[lib.unpack(lib.pack(e,e in yes)) for e in sorted(yes|no)])
    if i==4:
        return dict(direct=lib.deliver('B',fact,26,'mixed',()),
                    redundant=lib.deliver('D',fact,26,'mixed',()))
    if i==5:
        return dict(before=lib.truth(sorted(obs),t),after=lib.truth(sorted(yes),t),
                    scope='positive observations only',received=sorted(extra-obs))
    if i==6:
        scores = {}
        for k,a in answers.items():
            mask = compatible(obs,no) if k=='before' else m
            scores[k] = lib.evaluate(dict(key=t,stage=k,name='participant',
                                          answer=classify(mask,t)),a)
        return dict(participant=scores or None)
    if i==7:
        return dict(original=lib.solve(q),relabeled=lib.solve(renamed(q)),
                    scope='positive observations only')
    if i==8:
        return dict(opposition=lib.hidden_answer(q),scope='positive observations, hidden poles')
    if i==9:
        r = lib.analyze(sorted(obs),t,sorted(extra))
        return dict(trace=r['trace'],scope='positive observations only')
    if i==10:
        return dict(tree=lib.imagine(seeds,2),curiosity=lib.curiosity(gs,t),
                    proposals=sorted(lib.imagine(seeds,2)))
    if i==11:
        return dict(two_query_plan=lib.plan(gs,t,2))
    if i==12:
        routes = lib.paths(yes)
        return dict(paths=routes,ticks={e:lib.TICKS[e] for e in routes},proposals=sorted(routes))
    if i==13:
        r = lib.carry(seeds)
        return dict(proposals=sorted(set(r['available'])-seeds),rounds=len(r['rounds']))
    if i==14:
        r = lib.transport(seeds,drop=(2,))
        return dict(decoded=r['decoded'],proposals=sorted(set(r['available'])-seeds))
    if i==15:
        return dict(unrestricted=lib.choose(gs,t,frozenset(PAIRS),2))
    if i==16:
        return dict(local=lib.heuristic(q,False),poles=lib.heuristic(q,True),
                    scope='scripted, positive observations only')
    if i==17:
        from lens016 import heuristic
        from lens007 import solve
        rows = {k:[(x,solve(x)[0])] for k,x in [('cube',q),('relabeled',renamed(q))]}
        a = {k:[dict(verdict=heuristic(v[0][0],True),confidence=1)] for k,v in rows.items()}
        return dict(scripted=lib.evaluate(rows,a),scope='positive observations, unit confidence')
    if i==18:
        return lib.solve(dict(q,absent=sorted(no)))
    if i==19:
        return lib.inspect(yes,no,ideas,t)
    if i==20:
        history = {}
        before = lib.trace(obs,no,ideas,2,t,history)
        after = lib.trace(yes,no,ideas,2,t,history)
        return dict(before=before,after=after)
    if i==21:
        r = lib.rebuild(dict(observed=sorted(yes),absent=sorted(no),ideas=sorted(ideas),target=t))
        return dict(rediscovered=r['rediscovered'],proposals=r['new_open'])
    if i==22:
        channels = {name:sorted(lib.generate(code,yes,hints-{t})[0])
                    for name,(code,hints) in PROGRAMS.items()}
        return dict(channels=channels,proposals=sorted(set().union(*channels.values())))
    if i==23:
        memory = read(HERE/'memory023.json')
        if not yes or any(r['base']==' '.join(sorted(yes)) for r in memory['samples']):
            return dict(skipped='empty signature or training base')
        decision = lib.select(memory,yes,'icoer')
        return dict(decision=decision,scope='positive signature only')
    if i==24:
        return dict(policies=lib.plan(m,t)[0] if classify(m,t)=='unknown' else {})
    if i==25:
        r = lib.reconstruct(dict(q,absent=sorted(no),depth=2))
        return dict(proposals=r['intersection'],icoer=r['icoer'],audit=r['audit'])


def link(label,data,parent):
    text = canonical(dict(stage=label,digest=digest(json.dumps(data,sort_keys=True,allow_nan=False))))
    content = dict(language='en',modality='json',context='lens026',text=text)
    return make(content,label,'workshop','lens026',digest(text),parents=[parent] if parent else [],
                operation='derive' if parent else 'create',created_ns='1')


def visit(event,mode='integral',lenses=()):
    state = parse(event)
    obs,extra,no,ideas,t,answers = state
    yes = obs|extra
    m = compatible(yes,no)
    require(mode in ('integral','individual','free','adaptive'),'Invalid mode')
    if mode in ('individual','free'):
        require(lenses and (mode!='individual' or len(lenses)==1),'Select module numbers')
        for i in lenses:
            module(i)
    else:
        require(not lenses,'Use individual or free to select modules')
    root = link('input',dict(event=event,mode=mode,lenses=list(lenses)),event.get('previous',{}).get('parent'))
    result = dict(event=event,mode=mode,lenses=list(lenses),worlds=m.bit_count(),
                  verdict=classify(m,t) if m else 'conflict',steps=[],narratons=[root])
    if not m:
        from lens019 import inspect
        result['conflict'] = inspect(yes,no,ideas,t)['core']
        result['narratons'].append(link('conflict',result['conflict'],root['id']))
        return result
    chosen = ALL if mode=='integral' else lenses
    sources = {}
    for index,i in enumerate(chosen):
        data = stage(i,state)
        step = dict(id=i,output=data)
        result['steps'].append(step)
        result['narratons'].append(link(f'{index}-{i:03}',step,result['narratons'][-1]['id']))
        for p in data.get('proposals',[]):
            if p!=t and classify(m,p)=='unknown':
                sources.setdefault(p,set()).add(i)
    diagnostic = dict(before=classify(compatible(obs,no),t),after=result['verdict'],
                      worlds_before=compatible(obs,no).bit_count(),worlds_after=m.bit_count(),
                      participant_answers=len(answers))
    if mode=='integral':
        outputs = {s['id']:s['output'] for s in result['steps']}
        require(outputs[1]['verdict']==outputs[18]['verdict']==outputs[19]['verdict']
                ==result['verdict'],'Independent verdicts disagree')
        diagnostic['participant'] = outputs[6]['participant']
        if len(answers)==2:
            first,last = (outputs[6]['participant'][k] for k in ('before','after'))
            diagnostic['accuracy_change'] = last['correct']-first['correct']
            diagnostic['brier_change'] = last['brier']-first['brier']
    if result['verdict']=='unknown':
        if mode=='adaptive':
            diagnostic['plan'] = cascade(yes,no,t)
        else:
            diagnostic['sources'] = {p:sorted(v) for p,v in sorted(sources.items())}
            scores = {q:hits(m,t,q) for q in sources}
            diagnostic['plan'] = decide(m,t,scores)
            diagnostic['loss_if_removed'] = {str(i):diagnostic['plan']['solved']-
                max((scores[q] for q in sources if sources[q]!={i}),default=0)
                for i in sorted(set().union(*sources.values()))}
    result['diagnostic'] = diagnostic
    result['narratons'].append(link('diagnostic',diagnostic,result['narratons'][-1]['id']))
    return result


GENERATORS = (10,12,13,14,21,22,25)


def pooled(bases):
    """Replay proposal sources from the integral visit, with identical eligibility."""
    from planning026 import tasks, random_max
    from collections import Counter
    stats = Counter()
    alone = Counter()
    omission = Counter()
    example = None
    for y,t,m in tasks(bases):
        state = (y,set(),set(),set(),t,{})
        scores = {q:hits(m,t,q) for q in PAIRS-{t} if classify(m,q)=='unknown'}
        pools = {i:set(stage(i,state)['proposals']) & scores.keys() for i in GENERATORS}
        pool = set.union(*pools.values())
        def best(options):
            return max((scores[q] for q in options),default=0)
        total = best(pool)
        pair = pools[22] | pools[25]
        stats.update(dict(tasks=1,worlds=m.bit_count(),scored=len(pool),solved=total,
                          unrestricted=best(scores),pair=best(pair),better=total>best(pair),
                          matched_random=float(random_max(scores.values(),len(pool)))))
        for i in GENERATORS:
            alone[str(i)] += best(pools[i])
            omission[str(i)] += total-best(set.union(*(p for j,p in pools.items() if j!=i)))
        if total>best(pair) and example is None:
            example = dict(observed=sorted(y),target=t,pair_solved=best(pair),
                           combined=decide(m,t,{q:scores[q] for q in pool}),
                           sources={str(i):sorted(v) for i,v in pools.items()})
    return dict(totals={k:round(v,6) for k,v in stats.items()},alone=alone,
                loss_if_removed=omission,example=example)


def resume(previous,reply):
    """A fresh visit can accept a supplied observation or explore an idea only."""
    require(reply in ('yes','no','idea'),'Invalid reply')
    checked = verify(previous)
    query = checked.get('diagnostic',{}).get('plan',{}).get('query')
    require(query,'No outstanding query')
    event = checked['event']
    yes = set(event['observed']) | set(event.get('verified_additions',[]))
    no = set(event.get('absent',[]))
    ideas = set(event.get('ideas',[]))
    if reply=='yes':
        yes.add(query)
    elif reply=='no':
        no.add(query)
    else:
        ideas.add(query)
    new = dict(observed=sorted(yes),absent=sorted(no),ideas=sorted(ideas),target=event['target'],
               previous=dict(parent=checked['narratons'][-1]['id'],query=query,reply=reply))
    return visit(new,checked['mode'],checked['lenses'])


def verify(trace):
    v = visit(trace['event'],trace['mode'],trace['lenses'])
    require(json.dumps(v,sort_keys=True)==json.dumps(trace,sort_keys=True),'Replay mismatch')
    return v


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--return-from',type=Path)
    p.add_argument('--reply',choices=['yes','no','idea'])
    modes.add_argument('--catalog',action='store_true')
    modes.add_argument('--individual',type=int)
    modes.add_argument('--free',nargs='+',type=int)
    modes.add_argument('--adaptive',action='store_true')
    modes.add_argument('--benchmark',action='store_true')
    modes.add_argument('--timing',type=int)
    modes.add_argument('--verify',type=Path)
    modes.add_argument('--native',nargs=argparse.REMAINDER)
    p.add_argument('--input',type=Path)
    a = p.parse_args()
    try:
        require(bool(a.return_from)==bool(a.reply),'Use --return-from with --reply')
        require(not a.input or not (a.return_from or a.catalog or a.benchmark or a.verify
                or a.timing is not None),'Input only applies to a new visit')
        if a.native is not None:
            require(a.native and not a.input,'Use --native NUMBER followed by native arguments')
            script = HERE/(module(int(a.native[0]))+'.py')
            return subprocess.call([sys.executable,str(script),*a.native[1:]])
        if a.return_from:
            out = resume(read(a.return_from),a.reply)
        elif a.catalog:
            out = catalog()
        elif a.benchmark:
            out = dict(replay025=benchmark(unseen()),fresh026=benchmark(additional()),integral=pooled(additional()))
        elif a.timing is not None:
            out = timing(list(additional()),a.timing)
        elif a.verify:
            b = read(a.verify)
            verify(b)
            out = dict(verified=True)
        else:
            mode = 'adaptive' if a.adaptive else 'individual' if a.individual is not None else (
                'free' if a.free else 'integral')
            ids = [a.individual] if mode=='individual' else a.free or []
            out = visit(read(a.input or HERE/'visit026.json'),mode,ids)
        print(json.dumps(out,indent=2,allow_nan=False))
    except (KeyError,ValueError,TypeError,OSError) as e:
        p.error(str(e))


if __name__=='__main__':
    sys.exit(main())
