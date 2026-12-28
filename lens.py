"""AYA Lens 0.1. Python 3.10+, standard library."""
import argparse, json, random, subprocess, sys
from collections import defaultdict
from itertools import combinations, permutations
from pathlib import Path
from statistics import mean

RING = '124875'
PAIRS = set(a+b for a,b in combinations('12345678',2))

def edge(a,b):
    return ''.join(sorted((a,b)))

def cube(s):
    return frozenset(edge(a,b) for a,b in zip(s,s[1:]+s[:1])) | frozenset(
        edge(a,'36'[i%2]) for i,a in enumerate(s))

CUBE = cube(RING)
WORLD = sorted({cube(p) for p in permutations(RING)}, key=sorted)

def family(obs):
    return [g for g in WORLD if obs <= g]

def classify(gs,t):
    flags = {t in g for g in gs}
    if not flags:
        raise ValueError('inconsistent evidence')
    return 'unknown' if len(flags)>1 else ('yes' if True in flags else 'no')

def network(periodic=True):
    adj = defaultdict(set)
    def join(a,b):
        adj[a].add(b)
        adj[b].add(a)
    for i in range(16):
        x,y = i%4,i//4
        n = 4*i
        for j in range(4):
            join(n+j,n+(j+1)%4)
        if periodic or x<3:
            join(n+1,4*(4*y+(x+1)%4)+3)
        if periodic or y<3:
            join(n+2,4*((i+4)%16))
    return adj

def route(adj,dest):
    queue = [[0]]
    seen = {0}
    for path in queue:
        if path[-1]==dest:
            return path
        for v in sorted(adj[path[-1]]-seen):
            seen.add(v)
            queue.append(path+[v])
    raise ValueError('disconnected')

def cases(rng,n,used):
    # Balance the initial logical verdict, not hidden truth.
    rows = []
    for label in ['yes','no','unknown']*n:
        for _ in range(20000):
            g = rng.choice(WORLD)
            obs = frozenset(rng.sample(sorted(g),rng.randint(6,10)))
            gs = family(obs)
            choices = [t for t in sorted(PAIRS-obs) if classify(gs,t)==label
                       and (obs,t) not in used]
            if choices:
                t = rng.choice(choices)
                used.add((obs,t))
                rows.append((g,obs,t))
                break
        else:
            raise ValueError('bank exhausted')
    rng.shuffle(rows)
    return rows

RULE = ('A hidden cube graph on 1..8 has opposite poles 3 and 6. Other labels are arbitrary. '
        'Observed edges are true. Missing edges are unobserved. For target return yes if forced, '
        'no if impossible, unknown otherwise. Confidence is probability your verdict is correct. '
        'When options exist choose one edge to inspect to resolve target. '
        'Return JSON only: verdict, confidence (0..1), query (edge string or null), '
        'note (optional brief observation about evidence, no private reasoning).')

def demo(p):
    obs,t = set(p['observed']),p['target']
    # Deliberately naive initial policy. The guided query uses model enumeration.
    q = None
    if p['options']:
        gs = family(obs)
        def cost(e):
            return sum(len(group) for b in [True,False]
                       if (group:=[g for g in gs if (e in g)==b])
                       and classify(group,t)=='unknown')
        q = min(p['options'],key=cost)
    if 'receipt' in p:
        e,b = p['receipt']
        answer = classify([g for g in family(obs) if (e in g)==b],t)
    else:
        answer = 'unknown'
    return dict(verdict=answer,confidence=0.6,query=q)

def ask(p,adapter):
    if adapter=="manual":
        print(json.dumps(p),flush=True)
        a = json.loads(input())
    elif adapter:
        raw = subprocess.run([sys.executable,adapter],input=json.dumps(p),
            text=True,encoding='utf8',capture_output=True,timeout=120,check=True)
        a = json.loads(raw.stdout)
    else:
        a = demo(p)
    if (a['verdict'] not in ('yes','no','unknown') or
        type(a['confidence']) not in (float,int) or not 0<=a['confidence']<=1 or
        (p['options'] and a.get('query') not in p['options'])):
        raise ValueError('invalid agent response')
    return {k:a.get(k) for k in ('verdict','confidence','query','note')}

def score(a,target):
    ok = int(a['verdict']==target)
    return dict(correct=ok,brier=(a['confidence']-ok)**2,
                overclaim=int(target=='unknown' and a['verdict']!='unknown'))

def run(seed,n,adapter=None,periodic=True):
    rng = random.Random(seed)
    adj = network(periodic)
    used,logs = set(),[]
    for phase in ['before','paired','after']:
        for i,(g,obs,t) in enumerate(cases(rng,n,used)):
            gs = family(obs)
            y = classify(gs,t)
            p = dict(task=RULE,observed=sorted(obs),target=t,options=[])
            if phase=='paired':
                p['options'] = sorted(PAIRS-obs-{t})
            a = ask(p,adapter)
            def record(arm,prompt,ans,truth,path=None,count=None):
                logs.append(dict(phase=phase,case=i,arm=arm,prompt=prompt,response=ans,
                    expected=truth,initial=y,compatible=len(gs) if count is None else count,
                    path=path,**score(ans,truth)))
            record('initial' if phase=='paired' else phase,p,a,y)
            if phase!='paired':
                continue
            arms = [('random',rng.choice(p['options'])),('guided',a['query'])]
            rng.shuffle(arms)
            for arm,e in arms:
                dest = (17*(8*(int(e[0])-1)+int(e[1])-1))%64
                path = route(adj,dest)
                # One hop per tick. Round trip budget 16.
                if 2*(len(path)-1)>16:
                    record(arm,p,a,y,path)
                    continue
                b = e in g
                left = [h for h in gs if (e in h)==b]
                post = dict(p,options=[],receipt=[e,b],
                            extra='receipt = [inspected edge, present boolean]. Apply this constraint.')
                record(arm,post,ask(post,adapter),classify(left,t),path,len(left))
    out = {}
    for arm in ['before','initial','random','guided','after']:
        rows = [r for r in logs if r['arm']==arm]
        amb = [r for r in rows if r['initial']=='unknown']
        out[arm] = dict(n=len(rows),accuracy=mean(r['correct'] for r in rows),
            brier=mean(r['brier'] for r in rows),overclaims=sum(r['overclaim'] for r in rows),
            ambiguous_start=len(amb),resolved=sum(r['expected']!='unknown' for r in amb),
            correct_resolutions=sum(r['expected']!='unknown' and r['correct'] for r in amb),
            timeouts=sum(bool(r['path']) and 'receipt' not in r['prompt'] for r in rows))
    for arm in ['guided','random']:
        pairs = defaultdict(dict)
        for r in logs:
            if r['arm'] in [arm,'initial']:
                pairs[r['case']][r['arm']]=r
        for key,test in [('changed',lambda a,b:a['response']['verdict']!=b['response']['verdict']),
                         ('gains',lambda a,b:a['correct']<b['correct']),
                         ('losses',lambda a,b:a['correct']>b['correct'])]:
            out[arm][key]=sum(test(v['initial'],v[arm]) for v in pairs.values())
    return out,logs

if __name__=='__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--adapter')
    cli.add_argument('--seed',type=int,default=2812)
    cli.add_argument('--n',type=int,default=30,choices=range(1,501),metavar='1..500')
    cli.add_argument('--passes',type=int,default=1)
    cli.add_argument('--open',action='store_true')
    cli.add_argument('--out',default='runs/demo')
    args=cli.parse_args()
    if args.passes<1:
        cli.error('positive passes required')
    root=Path(args.out)
    root.mkdir(parents=True,exist_ok=False)
    for j in range(args.passes):
        result,trace=run(args.seed+j,args.n,args.adapter,not args.open)
        report=dict(version='0.1',participant='external' if args.adapter else 'script',
                    periodic=not args.open,seed=args.seed+j,metrics=result,
                    delta_after_before=result['after']['accuracy']-result['before']['accuracy'])
        (root/f'private-{j}.json').write_text(json.dumps(trace,indent=2),encoding='utf8')
        public=json.dumps(report,indent=2)
        (root/f'summary-{j}.json').write_text(public,encoding='utf8')
        print(public)
