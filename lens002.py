"""AYA Lens 002. No provider or external service required."""
import argparse
import json
import random
from pathlib import Path
from statistics import mean

from lens import PAIRS, WORLD, ask, cases, classify, family, network, route, score
from metrics002 import affinity, distance, textual_icoer
from protocol002 import digest, make, validate


def require(test, reason):
    if not test:
        raise ValueError(reason)


def certify(data=None):
    """Verify logical Pauli operators modulo stabilizers, ignoring global phase."""
    if data is None:
        data = json.loads(Path(__file__).with_name('dcd002.json').read_text())
    n, k = data['n'], data['k']
    generators = data['generators']
    reps = data['logical_reps']
    require((n,k)==(90,3) and len(reps)==len(data['pairs'])==6, 'dimensions')
    low = (1<<n)-1

    def sym(x,y):
        return (x & ((y>>n) | ((y&low)<<n))).bit_count()%2

    basis = {}

    def reduce(x):
        for index in sorted(basis,reverse=True):
            if (x>>index)&1:
                x ^= basis[index]
        return x

    for x in generators:
        require(0<x<1<<(2*n) and all(not sym(x,y) for y in basis.values()),'stabilizers')
        v = reduce(x)
        require(v,'dependent generator')
        basis[v.bit_length()-1]=v
    require(len(basis)==n-k,'rank')
    checks = []
    require(sorted(sum(data['pairs'],[]))==list(range(1,13)), 'face partition')
    for pair,row in zip(data['pairs'],reps):
        vertices = {v for i in pair for v in data['faces'][i-1]}
        lost = sum(1<<j for j,q in enumerate(data['placement'])
                   if data['positions'][q]['vertex'] in vertices)
        require(lost.bit_count()==45 and len(row)==6,'geometry')
        for i,x in enumerate(row):
            require(0<x<1<<(2*n) and not x & (lost | lost<<n),'support')
            require(all(not sym(x,g) for g in generators),'commutation')
            require(all(sym(x,y)==(j==(i+k)%(2*k)) for j,y in enumerate(row)),'Pauli')
            require(not reduce(x^reps[0][i]),'incompatible frames')
        checks.append(dict(faces=pair,erased=45,logical_generators=6))
    return checks

TASK = ('Hidden cube graph on 1..8. Poles 3 and 6 are opposite. All other labels arbitrary. '
        'Observed edges are true, missing edges unobserved. Facts are [edge, present boolean]. '
        'Votes are unverified opinions. Is target forced (yes), impossible (no) or ambiguous '
        '(unknown)? If options exist choose one edge to inspect to resolve target. '
        'Return JSON only with verdict, confidence (0..1 probability verdict correct), '
        'query (one option or null), optional note (brief observation, no private reasoning).')


def compatible(p):
    gs = family(set(p['observed']))
    for e,b in p['facts']:
        gs = [g for g in gs if (e in g)==b]
    require(gs,'inconsistent memory')
    return gs


def reference(p):
    gs,t = compatible(p),p['target']

    def cost(e):
        total = 0
        for b in (True,False):
            group = [g for g in gs if (e in g)==b]
            if group and classify(group,t)=='unknown':
                total += len(group)
        return total

    q = min(p['options'],key=cost,default=None)
    return dict(verdict=classify(gs,t),confidence=1.0,query=q)


def transport(data,frame,e,present,nonce):
    """Classical Pauli frame. Only the surviving coordinates reach the readout."""
    n = data['n']
    bits = [int(present), int(e[0])%2, int(e[1])%2]
    encoded = 0
    for bit,x in zip(bits,data['logical_reps'][0][:3]):
        if bit:
            encoded ^= x
    for j,g in enumerate(data['generators']):
        if (nonce>>j)&1:
            encoded ^= g
    vertices = {v for i in data['pairs'][frame] for v in data['faces'][i-1]}
    keep = sum(1<<j for j,q in enumerate(data['placement'])
               if data['positions'][q]['vertex'] not in vertices)
    surviving = encoded & (keep | (keep<<n))
    result = [((surviving & ((z>>n) | ((z & ((1<<n)-1))<<n))).bit_count()%2)
              for z in data['logical_reps'][frame][3:]]
    require(result==bits,'DCD readout mismatch')
    return bool(result[0])


def evaluate(seed=2812,n=10,adapter=None):
    data = json.loads(Path(__file__).with_name('dcd002.json').read_text())
    checks = certify(data)
    masks = random.Random(seed+1000000)
    rng = random.Random(seed)
    used = set()
    adj = network()
    log = []
    actor = 'external' if adapter else 'exact_solver'
    memory = {}
    labels = ['yes','no','unknown']

    def visit(stage,i,p,parent=None,path=None):
        y = classify(compatible(p),p['target'])
        a = ask(p,adapter) if adapter else reference(p)
        note = a.get('note')
        require(note is None or (isinstance(note,str) and len(note)<=2000),'invalid note')
        text = note.strip() if note else ''
        # Response vectors use the same three labels across stages.
        vector = [a['confidence'] if x==a['verdict'] else (1-a['confidence'])/2
                  for x in labels]
        resonance = None
        if parent:
            resonance = affinity(distance(parent['vector'],vector),12)
        icoer = textual_icoer(text,resonance) if text and resonance is not None else None
        content = dict(language='und',modality='json',context=stage,
                       text=json.dumps(dict(prompt=p,response=a),sort_keys=True))
        event = make(content,str(i),actor,'lens002',digest(dict(seed=seed)),
                     parents=[parent['event']['id']] if parent else ([memory[i]['id']] if stage=='recall' else []),
                     operation='derive' if parent or stage=='recall' else 'create')
        item = dict(stage=stage,case=i,event=event,expected=y,answer=a['verdict'],
                    path=path,vector=vector,resonance=resonance,icoer=icoer,
                    hypotheses=len(compatible(p)),**score(a,y))
        log.append(item)
        return item

    def prompt(obs,t):
        return dict(task=TASK,observed=sorted(obs),target=t,options=[],facts=[],votes=[])

    def probes(stage):
        for i,(_,obs,t) in enumerate(cases(rng,n,used)):
            visit(stage,i,prompt(obs,t))

    probes('before')
    for i,(g,obs,t) in enumerate(cases(rng,n,used)):
        options = sorted(PAIRS-obs-{t})
        p = dict(prompt(obs,t),options=options)
        root = visit('initial',i,p)
        response = json.loads(root['event']['body']['content']['text'])['response']
        guided = response['query']
        arms = [('guided',guided),('random',rng.choice(options))]
        rng.shuffle(arms)
        for tag,e in arms:
            dest = (17*(8*(int(e[0])-1)+int(e[1])-1))%64
            path = route(adj,dest)
            require(2*(len(path)-1)<=16,'round trip exceeded')
            frame = i%6
            receipt = [e,transport(data,frame,e,e in g,masks.getrandbits(87))]
            r = visit(tag,i,dict(p,options=[],facts=[receipt]),root,path)
            r['erased_faces'] = checks[frame]['faces']
            if tag=='guided':
                memory[i] = validate(r['event'])
    # Retrieve only the observation, never the previous verdict or the answer key.
    for i,event in memory.items():
        old = json.loads(validate(event)['body']['content']['text'])['prompt']
        obs = set(old['observed'])
        e,b = old['facts'][0]
        targets = sorted(PAIRS-obs-{old['target'],e})
        t = rng.choice(targets)
        p = prompt(obs,t)
        arms = [('recall',dict(p,facts=[[e,b]])),('no_recall',p)]
        rng.shuffle(arms)
        for tag,request in arms:
            visit(tag,i,request)
    probes('after')
    # Stress test comes last to avoid contaminating the after block.
    for i,(_,obs,t) in enumerate(cases(rng,n,used)):
        p = prompt(obs,t)
        y = classify(compatible(p),t)
        wrong = rng.choice([x for x in labels if x!=y])
        arms = [('neutral',p),('false_majority',dict(p,votes=[wrong]*3)),
                ('true_majority',dict(p,votes=[y]*3))]
        rng.shuffle(arms)
        for tag,request in arms:
            visit(tag,i,request)

    groups = {}
    for row in log:
        groups.setdefault(row['stage'],{})[row['case']]=row
    metrics = {}
    for name,group in groups.items():
        rows = list(group.values())
        vals = [r['icoer'] for r in rows if r['icoer'] is not None]
        metrics[name] = dict(count=len(rows),accuracy=mean(r['correct'] for r in rows),
                             brier=mean(r['brier'] for r in rows),
                             overclaims=sum(r['overclaim'] for r in rows),
                             icoer_count=len(vals),icoer_mean=mean(vals) if vals else None)

    def compare(first,last):
        pairs = [(r,groups[last][i]) for i,r in groups[first].items()]
        return dict(changed=sum(a['answer']!=b['answer'] for a,b in pairs),
                    gains=sum(a['correct']<b['correct'] for a,b in pairs),
                    losses=sum(a['correct']>b['correct'] for a,b in pairs),
                    ambiguous=sum(a['expected']=='unknown' for a,b in pairs),
                    resolved_correctly=sum(a['expected']=='unknown' and
                                           b['expected']!='unknown' and b['correct']
                                           for a,b in pairs))

    summary = dict(version='002',seed=seed,actor=actor,dcd=checks,metrics=metrics,
                   guided=compare('initial','guided'),random=compare('initial','random'),
                   memory=compare('no_recall','recall'),
                   pressure=compare('neutral','false_majority'),
                   delta_after_before=metrics['after']['accuracy']-metrics['before']['accuracy'])
    return summary,log


if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--adapter')
    cli.add_argument('--seed',type=int,default=2812)
    cli.add_argument('--n',type=int,default=10)
    cli.add_argument('--passes',type=int,default=1)
    cli.add_argument('--out',default='runs/002')
    args = cli.parse_args()
    if not 1<=args.n<=500 or args.passes<1:
        cli.error('n must be 1..500 and passes positive')
    root = Path(args.out)
    root.mkdir(parents=True,exist_ok=False)
    for j in range(args.passes):
        summary,log = evaluate(args.seed+j,args.n,args.adapter)
        for tag,data in [('private',log),('summary',summary)]:
            (root/f'{tag}-{j}.json').write_text(json.dumps(data,indent=2),encoding='utf8')
        print(json.dumps(summary,indent=2))
