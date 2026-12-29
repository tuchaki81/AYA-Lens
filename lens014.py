"""AYA Lens 014. Run the chromatic experiment alongside the unmodified 013 control."""
import argparse
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import sqlite3

from chromatic014 import (Y, GROUPS, CHANNELS, rgb, mix, activate, restore,
                          delta, turn, terminals, audit)
from lens import PAIRS, WORLD, classify
from lens010 import DEMO
from lens011 import contributions
from lens012 import compatible
from lens013 import carry, run


def transport(seeds,phase=0,channels='RGB',depth=2,erase=(),drop=()):
    """Only permit packets whose changed bits all fit the active channels."""
    if not channels or set(channels)-set(CHANNELS) or not set(seeds)<=PAIRS:
        raise ValueError('Expected RGB channel letters and ordered reference pairs')
    codes = {e:''.join(sorted(str(turn(int(v),phase)) for v in e)) for e in sorted(seeds)}
    if not set(drop)<=set(range(1,7)):
        raise ValueError('Use channel positions 1 through 6')
    decoded = {}
    for n in Y:
        word = ''.join('?' if i in drop else bit for i,bit in enumerate(rgb(n)+rgb(9-n),1))
        decoded[str(n)] = restore(word[:3],word[3:])
    selected = {}
    for e,pair in codes.items():
        a,b = (decoded[s].get('vertex') for s in pair)
        if a and b and set(delta(a,b)) <= set(channels):
            selected[e] = str(a)+str(b)
    trace = carry(selected.values(),depth,erase)
    def decode(p):
        return ''.join(sorted(str(turn(int(v),-phase)) for v in p))
    received = sorted(decode(p) for p in trace['available'])
    parents = {decode(p):dict(scale=r['scale'],origins=[
        [axis,decode(a),decode(b)] for axis,a,b in r['origins']])
        for p,r in trace['parents'].items()}
    links = [list(out) for out,_ in terminals() if out[-1] in channels]
    return dict(phase=phase%6,decoded=decoded,channels=channels,enabled_outputs=links,encoded=selected,
                blocked=sorted(set(seeds)-selected.keys()),available=received,
                parents=parents,rounds=trace['rounds'])


def experiment(old,sources,ideas=(),phase=0,channels='RGB',depth=2,erase=(),drop=(),**kwargs):
    if not 1<=depth<=7 or not set(erase)<=set(range(1,31)):
        raise ValueError('Depth must be 1–7 and erased J addresses must be 1–30')
    control = run(old.get('control',{}),sources,ideas,erase,depth,**kwargs)
    n = control['nucleus']
    seeds = set(control['observed']) | set(control['origins']) | set(n['recall'])
    branch = transport(seeds,phase,channels,depth,erase,drop)
    previous = old.get('chromatic',{}).get('history',{})
    cues = set(ideas) | (set(control['observed'])-set(old.get('observed',[])))
    cues |= set(control['absent'])-set(old.get('absent',[]))
    cues.update(p for k,v in sources.items() if k not in old.get('control',{}).get('sources',{}) for p in v)
    vertices = set(''.join(cues))
    recall = sorted(p for p in previous if vertices.intersection(p))
    branch['recall'] = recall
    branch['history'] = {**previous,**branch['parents']}
    # An activated address proposes its three incident pairs for review.
    # Keep this second stage separate from the matched transport comparison.
    edges = set(branch['available']) | set(recall)
    activations = {}
    questions = set()
    for group in GROUPS.values():
        for t in combinations(group,3):
            center = activate(t)
            incident = {''.join(sorted(str(center)+str(v))) for v in t}
            if len(incident & edges)>=2:
                activations[''.join(map(str,t))] = dict(center=center,missing=sorted(incident-edges))
                questions.update(incident-edges)
    branch['activations'] = activations
    branch['suggested'] = sorted(questions)
    for p in questions:
        branch['history'].setdefault(p,dict(activation_visit=control['visit']))
    m = compatible(control['observed'],control['absent'])
    worlds = [g for i,g in enumerate(WORLD) if m & (1<<i)]
    branch['verdicts'] = {e:classify(worlds,e) for e in sorted(edges|questions)}
    branch['review'] = {e:classify(worlds,e) for e in sorted(branch['history'])}
    branch['changes'] = {e:[v,branch['review'][e]] for e,v in
                         old.get('chromatic',{}).get('review',{}).items() if branch['review'][e]!=v}
    branch['extra'] = sorted(set(branch['parents'])-set(n['parents']))
    branch['missing'] = sorted(set(n['parents'])-set(branch['parents']))
    control.pop('draft',None)
    return dict(visit=control['visit'],worlds=len(worlds),observed=control['observed'],
                absent=control['absent'],control=control,chromatic=branch)


def visit(path=None,sources=None,**kwargs):
    if not path:
        return experiment({},sources or {},**kwargs)
    Path(path).parent.mkdir(parents=True,exist_ok=True)
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS aya014(id INTEGER PRIMARY KEY, report TEXT)')
            row = db.execute('SELECT report FROM aya014 ORDER BY id DESC LIMIT 1').fetchone()
            result = experiment(json.loads(row[0]) if row else {},sources or {},**kwargs)
            db.execute('INSERT INTO aya014(report) VALUES (?)',(json.dumps(result),))
        return result
    finally:
        db.close()


def benchmark():
    report = audit()
    report['mix'] = dict(additive=mix([5,3,2]),subtractive=mix([4,6,7],True))
    phases = []
    for i in range(6):
        r = visit(ideas=DEMO,phase=i,target='57')
        b = r['chromatic']
        phases.append(dict(phase=i,generated=sorted(b['parents']),suggested=b['suggested'],
                           open=sorted(e for e,v in b['verdicts'].items() if v=='unknown'),
                           worlds=r['worlds']))
    report['phases'] = phases
    trials = []
    for k in range(7):
        counts = Counter()
        for n in Y:
            for loss in combinations(range(6),k):
                word = ''.join('?' if i in loss else x for i,x in enumerate(rgb(n)+rgb(9-n)))
                result = restore(word[:3],word[3:])
                if result.get('vertex',n)!=n:
                    raise ArithmeticError('Incorrect reconstruction')
                counts[result['status']]+=1
        trials.append(dict(erased=k,recovered=counts['recovered'],unknown=counts['unknown']))
    report['erasure_trials'] = trials
    return report


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--benchmark',action='store_true',help='Reproduce the fixed offline study')
    p.add_argument('--memory',type=Path)
    p.add_argument('--memorial',action='store_true',help='Read marked public suggestions')
    p.add_argument('--ideas',nargs='*')
    p.add_argument('--observed',nargs='+',default=[])
    p.add_argument('--absent',nargs='+',default=[])
    p.add_argument('--target')
    p.add_argument('--phase',type=int,choices=range(6),default=0)
    p.add_argument('--channels',default='RGB')
    p.add_argument('--depth',type=int,choices=range(1,8),default=2)
    p.add_argument('--drop',type=int,nargs='+',choices=range(1,7),default=[])
    p.add_argument('--erase',type=int,nargs='+',default=[])
    args = p.parse_args()
    try:
        if args.benchmark:
            if any((args.memory,args.memorial,args.ideas is not None,args.target,args.observed,
                    args.absent,args.phase,args.channels!='RGB',args.drop,args.depth!=2,args.erase)):
                p.error('Run --benchmark alone')
            result = benchmark()
        else:
            src,records = contributions() if args.memorial else ({},{})
            ideas = args.ideas if args.ideas is not None else ([] if args.memory or args.memorial else DEMO)
            result = visit(args.memory,src,ideas=ideas,records=records,phase=args.phase,
                           channels=args.channels,depth=args.depth,erase=args.erase,drop=args.drop,
                           observed=args.observed,absent=args.absent,target=args.target)
        print(json.dumps(result,indent=2,sort_keys=True))
    except ValueError:
        p.error('Check ordered pairs, channels, receiver IDs and consistency of evidence or feed records.')
    except (OSError,sqlite3.Error,KeyError) as error:
        p.error(str(error))
