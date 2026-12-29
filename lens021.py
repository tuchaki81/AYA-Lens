"""Complementary questions on reference addresses. Evidence stays independent."""
import argparse
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations, product
import json
from math import comb
from pathlib import Path

from chromatic014 import describe, restore, rgb
from lens import PAIRS, edge
from lens015 import GATES as SIX, WORLDS, choose, experiment, proposals
from lens019 import TARGETS, inspect
from lens020 import compatible, classify, origins
from nucleo013 import G, LEVEL
from protocol002 import canonical, digest, loads, make, validate

GATES = SIX + ('inquiry',)
NINE = '18 27 36 45'
BASE = {'13','15','24','37'}
IDEAS = {'12','23'}


def pairings(rest='124578'):
    if not rest:
        yield ['36']
        return
    for partner in rest[1:]:
        for tail in pairings(rest[1:].replace(partner,'')):
            yield [rest[0]+partner]+tail


MAPS = {' '.join(sorted(row)):{x:y for a,b in row for x,y in ((a,b),(b,a))}
        for row in pairings()}


def flip(p,orientation=NINE):
    if p not in PAIRS or orientation not in MAPS:
        raise ValueError('Expected an ordered pair and a registered orientation')
    m = MAPS[orientation]
    return edge(m[p[0]],m[p[1]])


def recover(first,context):
    a,b = restore(first,context),restore(context,first)
    if a['status']!='recovered':
        return a
    return dict(status='recovered',address=describe(a['vertex']),opposite=describe(b['vertex']),
                repaired='?' in first,context_completed='?' in context,
                already_supplied='?' not in context)


def expand(seeds,orientation=NINE):
    parents = {}
    for p in sorted(seeds):
        parents.setdefault(flip(p,orientation),[]).append(p)
    return parents


def rebuild(event):
    allowed = {'observed','absent','ideas','target','depth','orientation','repairs'}
    if type(event)!=dict or set(event)-allowed:
        raise ValueError('Unexpected fields')
    for key in ('observed','absent','ideas'):
        if key in event and (type(event[key])!=list or not set(event[key])<=PAIRS):
            raise ValueError('Use lists of ascending pairs')
    yes,no,ideas = (set(event.get(k,[])) for k in ('observed','absent','ideas'))
    target = event['target']
    depth = event.get('depth',2)
    orientation = event.get('orientation',NINE)
    if type(depth)!=int or not 1<=depth<=7 or orientation not in MAPS:
        raise ValueError('Invalid depth or orientation')
    if type(event.get('repairs',[]))!=list:
        raise ValueError('Use a list of repairs')
    repairs,restored = [],set()
    for item in event.get('repairs',[]):
        if type(item)!=list or len(item)!=2:
            raise ValueError('A repair needs two endpoints')
        if any(type(v)!=list or len(v)!=2 or any(type(x)!=str for x in v) for v in item):
            raise ValueError('Expected two address strings per endpoint')
        endpoints = [recover(*v) for v in item]
        row = dict(endpoints=endpoints)
        if all(v['status']=='recovered' for v in endpoints):
            p = edge(*(str(v['address']['vertex']) for v in endpoints))
            if p not in PAIRS:
                raise ValueError('A pair needs distinct endpoints')
            row['restored_pair'] = p
            restored.add(p)
        repairs.append(row)
    audit = inspect(yes,no,ideas,target)
    if audit['status']=='conflict':
        return dict(audit=audit,repairs=repairs)
    m = compatible(yes,no)
    dreams,paths = origins(yes,ideas,depth)
    old = set(dreams)|set(paths)|ideas|restored|yes|no
    seeds = old-no
    parents = expand(seeds,orientation)
    notes = {}
    for p,(source,) in sorted(parents.items()):
        tags = [k for k,s in [('observed',yes),('idea',ideas),('dream',dreams),
                              ('geometry',paths),('restored',restored)] if source in s]
        notes[p] = dict(source=source,origins=tags,duplicate=p in old,
                        fixed=p==source,verdict=classify(m,p),
                        dissonance=inspect(yes,no,ideas,p)['new_joint_cycle_if_present'])
    return dict(audit=audit,repairs=repairs,orientation=orientation,
                previously_available=target in old,generated_before=target in dreams or target in paths,
                rediscovered=target in parents and target not in old,
                new_open=sorted(p for p,r in notes.items() if not r['duplicate'] and
                                r['verdict']=='unknown'),inquiries=notes)


def trace(event):
    report = rebuild(event)
    chain = []
    for label,data in [('input',event),('repair',report['repairs']),
                       ('inquiry',report.get('inquiries',{})),('audit',report['audit'])]:
        content = dict(language='en',modality='json',context='lens021-'+label,text=canonical(data))
        chain.append(make(content,label,'workshop','lens021',digest(event),
                          parents=[chain[-1]['id']] if chain else [],
                          operation='derive' if chain else 'create',created_ns=str(len(chain)+1)))
    return dict(report=report,narratons=chain)


def verify(bundle):
    for entry in bundle['narratons']:
        validate(entry)
    return trace(loads(bundle['narratons'][0]['body']['content']['text']))==bundle


@lru_cache(None)
def score(pool):
    rows = [choose(WORLDS,t,pool,2) for t in TARGETS]
    return dict(solved=sum(r[0] for r in rows),queries=sum(r[1] for r in rows),
                first=[r[2] for r in rows])


def select(pool):
    ranked = {}
    for name in sorted(MAPS):
        new = sorted(set(expand(pool,name)).intersection(TARGETS)-pool)
        ranked[name] = dict(score(pool.union(new)),added=new)
    best = min(ranked,key=lambda k:(-ranked[k]['solved'],ranked[k]['queries'],k))
    return best,ranked


def allocate(inputs):
    pools = [frozenset().union(*(inputs[k] for j,k in enumerate(GATES) if i>>j&1))
             for i in range(128)]
    v = [score(p)['solved'] for p in pools]
    values = {}
    for j,k in enumerate(GATES):
        bit = 1<<j
        phi = sum((v[i|bit]-v[i])/(7*comb(6,i.bit_count())) for i in range(128) if not i&bit)
        values[k] = dict(shapley=round(phi,6),alone=v[bit],loss_if_removed=v[-1]-v[127^bit])
    return dict(coverage=v,channels=values)


def planning():
    state = experiment({}, {},ideas=sorted(IDEAS),target='57',phase=2)
    inputs = proposals(state)
    pool = frozenset().union(*inputs.values())
    best,ranked = select(pool)
    missing = sorted(set(TARGETS)-pool)
    controls = {' '.join(s):score(pool.union(s)) for n in range(len(missing)+1)
                for s in combinations(missing,n)}
    arms = {}
    for label,name in [('sum9',NINE),('adaptive',best)]:
        proposals7 = set(expand(pool,name))
        arms[label] = dict(orientation=name,allocation=allocate(dict(inputs,inquiry=proposals7)),
                           open_duplicates=sorted(proposals7 & pool & set(TARGETS)),
                           dream_links=expand(inputs['dreams'],name))
    return dict(targets=TARGETS,gates=list(GATES),baseline=score(pool),
                observations_only=score(pool.union(expand(BASE))),orientations=ranked,
                selected=best,subset_controls=controls,arms=arms)


def damage(a,mask):
    s = ''.join('?' if bit else c for c,bit in zip(rgb(a)+rgb(9-a),mask))
    return s[:3],s[3:]


def masks():
    c = Counter()
    for a in range(1,9):
        for mask in product([0,1],repeat=6):
            first,second = damage(a,mask)
            r = recover(first,second)
            if r['status']!='recovered':
                c[r['status']] += 1
                continue
            if r['address']['vertex']!=a or r['opposite']['vertex']!=9-a:
                raise ValueError('Incorrect recovery')
            c['both' if '?' in first and '?' in second else 'first' if '?' in first else
              'second' if '?' in second else 'intact'] += 1
    return dict(c)


def route(layer,a,cut=False):
    """Carry a remote complement only along actual edges in two neighboring layers."""
    if not 1<=layer<LEVEL or not 1<=a<=8:
        raise ValueError('Invalid internal layer or vertex')
    source = 62*(layer+1)+8-a
    destination = 62*layer+a-1
    queue = deque([[source]])
    seen = {source}
    while queue:
        path = queue.popleft()
        u = path[-1]
        if u==destination:
            return path
        for v in sorted(G[u]):
            if v in seen or v//62 not in (layer,layer+1) or (cut and u//62!=v//62):
                continue
            seen.add(v)
            queue.append(path+[v])
    return []


def transfer(layer,a,first,payload,cut=False):
    """Known endpoints, explicit remote payload, lossless hops or a severed link."""
    path = route(layer,a,cut)
    return path,recover(first,payload if path else '???')


def scales():
    rows = []
    for layer in range(1,LEVEL):
        for a in range(1,9):
            path,receipt = transfer(layer,a,'???',rgb(9-a))
            _,cut = transfer(layer,a,'???',rgb(9-a),True)
            _,missing = transfer(layer,a,'???','?'+rgb(9-a)[1:])
            rows.append(dict(layer=layer,vertex=a,path=path,hops=len(path)-1 if path else None,
                             restored=receipt.get('address',{}).get('vertex'),
                             cut=cut['status'],incomplete=missing['status']))
    return rows


def loss():
    evidence = sorted(BASE)+['-25','-45']
    counts = Counter()
    examples = {}
    for flags in product([0,1],repeat=6):
        kept = {x for x,keep in zip(evidence,flags) if keep}
        event = dict(observed=sorted(kept & BASE),absent=sorted(x[1:] for x in kept if x[0]=='-'),
                     target='57',ideas=sorted(IDEAS))
        r = rebuild(event)
        origin = 'original' if r['generated_before'] else 'complement' if r['rediscovered'] else 'missing'
        counts[origin+'_'+r['audit']['verdict']] += 1
        if len(kept)>=5:
            examples[','.join(sorted(set(evidence)-kept)) or 'none'] = dict(
                origin=origin,verdict=r['audit']['verdict'],source=r['inquiries'].get('57'))
    return dict(counts=dict(counts),omissions=examples)


def benchmark():
    return dict(masks=masks(),loss=loss(),planning=planning(),scales=scales())


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--benchmark',action='store_true')
    modes.add_argument('--input',type=Path)
    modes.add_argument('--verify',type=Path)
    a = p.parse_args()
    try:
        if a.verify:
            if not verify(loads(a.verify.read_text())):
                raise ValueError('Replay mismatch')
            data = dict(verified=True)
        elif a.benchmark:
            data = benchmark()
        else:
            data = trace(loads((a.input or Path(__file__).with_name('visit021.json')).read_text()))
        print(json.dumps(data,indent=2,allow_nan=False))
    except (ValueError,TypeError,IndexError,KeyError,OSError) as exc:
        p.error(str(exc))
