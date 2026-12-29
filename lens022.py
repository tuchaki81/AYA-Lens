"""Open generative inheritance. Seeds are bounded data, never executable code."""
import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import re

from lens import PAIRS
from lens010 import imagine
from lens012 import paths
from lens020 import GRAPHS, MASK, classify, compatible
from lens021 import BASE, flip, route, LEVEL, recover, rgb
from protocol002 import canonical, digest, loads, make, require

HERE = Path(__file__).parent
OPS = {'dream','flip','path'}


def read(path):
    return loads(Path(path).read_text(encoding='utf-8'))


def pairs(xs):
    require(type(xs) is list and all(type(x) is str and x in PAIRS for x in xs)
            and len(set(xs)) == len(xs), 'Expected distinct ascending pairs')
    return set(xs)


def record(data, label, parents):
    content = dict(language='en', modality='json', context='lens022', text=canonical(data))
    op = 'compose' if len(parents)>1 else 'derive' if parents else 'create'
    return make(content,label,'workshop','lens022',digest(data),parents=parents,
                operation=op,created_ns='1')


def compile_seed(seed):
    require(type(seed) is dict and set(seed)=={'schema','nodes','use'}
            and seed['schema']=='aya-seed/022','Invalid archive')
    nodes = seed['nodes']
    require(type(nodes) is list and 1<=len(nodes)<=32,'Expected 1 to 32 nodes')
    programs, lineage = {}, {}
    for node in nodes:
        require(type(node) is dict and set(node)=={'name','steps','parents','ideas'},'Invalid node')
        name, parents, steps = node['name'], node['parents'], node['steps']
        require(type(name) is str and re.fullmatch('[a-z][a-z0-9_-]{0,31}',name)
                and name not in programs,'Invalid or repeated name')
        require(type(parents) is list and len(parents)<=2 and
                all(type(p) is str and p in programs for p in parents)
                and len(set(parents))==len(parents),'Use distinct earlier parents')
        require(type(steps) is list and all(type(x) is str and x in OPS for x in steps),
                'Unknown operation')
        code = [step for p in parents for step in programs[p][0]] + steps
        hints = pairs(node['ideas']).union(*(programs[p][1] for p in parents))
        require(1<=len(code)<=6,'Expected 1 to 6 expanded steps')
        programs[name] = (code,hints)
        lineage[name] = record(node,name,[lineage[p]['id'] for p in parents])
    require(type(seed['use']) is str and seed['use'] in programs,'Unknown selection')
    return programs,lineage


def generate(code, observed, ideas):
    known = observed | ideas
    stages = []
    for op in code:
        if op=='dream':
            candidates = set(imagine(known,1))
        elif op=='flip':
            candidates = {flip(p) for p in known}
        elif op=='path':
            candidates = set(paths(observed))
        else:
            raise ValueError('Unknown operation')
        stages.append(sorted(candidates-known))
        known.update(candidates)
    return set().union(*stages), stages


def subsets(xs):
    for n in range(len(xs)+1):
        yield from combinations(xs,n)


def minima(code, observed, ideas, target):
    """All inclusion-minimal tagged inputs and shortest ordered subprograms."""
    labels = sorted(['+'+x for x in observed]+['?'+x for x in ideas])
    require(len(labels)<=12,'At most 12 positive and idea inputs for exhaustive search')
    found = []
    for subset in subsets(labels):
        if any(set(s)<=set(subset) for s in found):
            continue
        yes = {x[1:] for x in subset if x.startswith('+')}
        hints = {x[1:] for x in subset if x.startswith('?')}
        if target in generate(code,yes,hints)[0]:
            found.append(list(subset))
    shortest = []
    for steps in subsets(code):
        if shortest and len(steps)>len(shortest[0]):
            break
        if target in generate(steps,observed,ideas)[0] and list(steps) not in shortest:
            shortest.append(list(steps))
    return dict(supports=found,minimum_size=len(found[0]) if found else None,
                shortest_programs=shortest)


def visit(seed, event):
    programs,lineage = compile_seed(seed)
    code,hints = programs[seed['use']]
    require(type(event) is dict and set(event)=={'observed','absent','ideas','target','forget'},
            'Invalid visit')
    yes,no,ideas,forget = (pairs(event[k]) for k in ('observed','absent','ideas','forget'))
    target = event['target']
    require(type(target) is str and target in PAIRS and target not in yes|no|ideas|hints,
            'Target must be withheld from selected inputs')
    require(forget<=yes|no|ideas and not ideas & (yes|no),'Ambiguous removal or missing item')
    require(len(yes)+len(ideas|hints)<=12,'Too many inputs')
    chain = [record(dict(event=event,use=seed['use']),'visit',[lineage[seed['use']]['id']])]
    rows = []
    for removed in [None]+event['forget']:
        for group in yes,no,ideas:
            group.discard(removed)
        m = compatible(yes,no)
        if not m:
            row = dict(removed=removed,status='conflict',worlds=0)
        else:
            questions,stages = generate(code,yes,ideas|hints)
            baseline = generate(['dream','dream'],yes,ideas)[0] | set(paths(yes))
            before,after = target in baseline,target in questions
            change = ('preserved' if before else 'recovered') if after else (
                'lost' if before else 'missing')
            row = dict(removed=removed,status='consistent',worlds=m.bit_count(),
                       verdict=classify(m,target),change=change,stages=stages,
                       gained=sorted(questions-baseline),lost=sorted(baseline-questions),
                       **minima(code,yes,ideas|hints,target))
        rows.append(row)
        chain.append(record(row,'replay',[chain[-1]['id']]))
    return dict(seed=seed,event=event,steps=code,inherited_ideas=sorted(hints),
                rows=rows,lineage=list(lineage.values())+chain)


def verify(bundle):
    return canonical(bundle)==canonical(visit(bundle['seed'],bundle['event']))


def compose(seed, left, right, name):
    """An ordered combination is a proposal. It carries no verified edges."""
    child = dict(name=name,parents=[left,right],steps=[],ideas=[])
    archive = dict(seed,nodes=seed['nodes']+[child],use=name)
    compile_seed(archive)
    return archive


def inherit(seed,event):
    """Smallest hint count, then shortest subsequence, for an empty recipient."""
    bundle = visit(seed,event)
    require(bundle['rows'][0]['status']=='consistent','Source conflict')
    inputs = sorted(set(event['observed']+event['ideas']+bundle['inherited_ideas']))
    code = bundle['steps']
    for n in range(len(inputs)+1):
        for steps in subsets(code):
            for hint in combinations(inputs,n):
                if event['target'] in generate(steps,set(),set(hint))[0]:
                    node = dict(name='portable',parents=[],steps=list(steps),ideas=list(hint))
                    return dict(schema='aya-seed/022',nodes=[node],use='portable')
    raise ValueError('No portable generator without verified facts')


def transfer(seed, depth, cut=None):
    """Transport a complementary copy of each 3-bit archive symbol to layer 1."""
    compile_seed(seed)
    require(2<=depth<=LEVEL and (cut is None or 1<=cut<depth),'Invalid route')
    raw = canonical(seed).encode()
    bits = ''.join(format(b,'08b') for b in raw)
    packets = [(bits+'00')[i:i+3] for i in range(0,len(bits),3)]
    symbols = Counter(packets)
    decoded = {}
    hops = 0
    for symbol,count in symbols.items():
        original = int(symbol,2)+1
        slot = 9-original
        payload = rgb(slot)
        for layer in range(depth-1,0,-1):
            path = route(layer,9-slot,cut==layer)
            if not path:
                return dict(status='unavailable',layer=layer)
            hops += count*(len(path)-1)
            receipt = recover('???',payload)
            slot = receipt['address']['vertex']
            payload = rgb(slot)
        decoded[symbol] = payload if depth%2==0 else rgb(9-slot)
    stream = ''.join(map(decoded.__getitem__,packets))[:len(bits)]
    restored = loads(bytes(int(stream[i:i+8],2) for i in range(0,len(stream),8)).decode())
    require(restored==seed,'Transport mismatch')
    return dict(status='recovered',depth=depth,hops=hops,symbols=sum(symbols.values()),
                seed=restored)


def cases():
    # One distinct four-edge base per labeled cube, independent of proposal quality.
    used = {tuple(sorted(BASE))}
    for g in sorted(tuple(sorted(g)) for g in GRAPHS):
        base = min((x for x in combinations(g,4) if x not in used),
                   key=lambda x:digest(list(x)))
        used.add(base)
        yield set(base)


def hits(m,target,query):
    return sum(branch.bit_count() for branch in (m & MASK[query],m & ~MASK[query])
               if branch and classify(branch,target)!='unknown')


def expected(scores,k):
    # Expected maximum over uniform k-subsets, with no replacement.
    if not k:
        return 0
    return sum(v*comb(i,k-1) for i,v in enumerate(sorted(scores)))/comb(len(scores),k)


def benchmark(seed):
    programs,_ = compile_seed(seed)
    totals = {k:Counter() for k in ['@baseline','@all',*programs]}
    bases = []
    for yes in cases():
        bases.append(sorted(yes))
        m = compatible(yes,set())
        opened = sorted(q for q in PAIRS if classify(m,q)=='unknown')
        for target in opened:
            scores = {q:hits(m,target,q) for q in opened if q!=target}
            pools = {'@baseline':generate(['dream','dream','path'],yes,set())[0],
                     '@all':set(scores)}
            for name,(steps,hints) in programs.items():
                # Mask any literal target before generation.
                pools[name] = generate(steps,yes,hints-{target})[0]
            for name,pool in pools.items():
                stats = totals[name]
                choices = pool & scores.keys()
                stats['cases'] += 1
                stats['world_targets'] += m.bit_count()
                stats['available_queries'] += len(choices)
                stats['solved'] += max((scores[q] for q in choices),default=0)
                stats['matched_random'] += expected(list(scores.values()),len(choices))
    for stats in totals.values():
        stats['matched_random'] = round(stats['matched_random'],4)
    event = read(HERE/'visit022.json')
    loss = {}
    facts = sorted(BASE)+['-25','-45']
    for name,(steps,hints) in programs.items():
        counts = Counter()
        for kept in subsets(facts):
            yes = set(kept) & BASE
            no = {x[1:] for x in kept if x.startswith('-')}
            q = generate(steps,yes,(set(event['ideas'])|hints)-{'57'})[0]
            counts[('generated_' if '57' in q else 'missing_')+classify(compatible(yes,no),'57')] += 1
        loss[name] = dict(counts)
    scales = []
    reference = visit(seed,event)['rows']
    for depth in range(2,LEVEL+1):
        run = transfer(seed,depth)
        same = visit(run.pop('seed'),event)['rows']==reference
        scales.append(dict(run,same_replay=same,cut=transfer(seed,depth,depth-1)['status']))
    return dict(archive=digest(seed),bases=bases,planning=totals,loss=loss,scales=scales)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed',type=Path,default=HERE/'seed022.json')
    parser.add_argument('--use')
    parser.add_argument('--input',type=Path,default=HERE/'visit022.json')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--verify',type=Path)
    modes.add_argument('--benchmark',action='store_true')
    modes.add_argument('--transfer',type=int)
    modes.add_argument('--compose',nargs=3,metavar=('LEFT','RIGHT','NAME'))
    modes.add_argument('--inherit',action='store_true')
    args = parser.parse_args()
    try:
        if args.verify:
            require(verify(read(args.verify)),'Replay mismatch')
            result = dict(verified=True)
        else:
            seed = read(args.seed)
            if args.use is not None:
                seed['use'] = args.use
            compile_seed(seed)
            if args.compose:
                result = compose(seed,*args.compose)
            elif args.inherit:
                result = inherit(seed,read(args.input))
            elif args.benchmark:
                result = benchmark(seed)
            elif args.transfer is not None:
                result = transfer(seed,args.transfer)
            else:
                result = visit(seed,read(args.input))
        print(json.dumps(result,indent=2,allow_nan=False))
    except (KeyError,ValueError,TypeError,OSError,RecursionError) as exc:
        parser.error(str(exc))


if __name__=='__main__':
    main()
