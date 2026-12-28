"""AYA Lens 003 • paired experiment and opt-in evidence exchange."""
import argparse
import json
import random
from collections import Counter
from pathlib import Path
from statistics import mean

from lens import PAIRS, ask, classify, score
from lens002 import compatible, evaluate, reference, require, TASK
from geometry003 import audit
from channel003 import channel
from protocol002 import make, validate, digest, loads
from metrics002 import affinity, distance, textual_icoer

EDGES = sorted(PAIRS)
MODES = ('mixed','clean','split','copies','stale','transition','phase_loss',
         'cycle','coherent_error','review','cuts')


def pack(e,b):
    return 1+2*EDGES.index(e)+int(b)


def unpack(x):
    if type(x)!=int or not 1<=x<=56:
        return None
    return [EDGES[(x-1)//2],(x-1)%2==1]


def record(i,stage,payload,actor,seed,parents=()):
    content=dict(language='und',modality='json',context=stage,
                 text=json.dumps(payload,sort_keys=True,allow_nan=False))
    return make(content,str(i),actor,'lens003',digest(dict(seed=seed)),
                parents=list(parents),operation='derive' if parents else 'create')


def donor(seed,n,adapter=None):
    # Real 002 run. Its guided evidence has already travelled via 4Y and DCD.
    base,trace=evaluate(seed,n,adapter)
    groups={}
    for row in trace:
        p=json.loads(validate(row['event'])['body']['content']['text'])['prompt']
        groups.setdefault(row['stage'],{})[row['case']]=p
    bundle=[]
    for i in range(3*n):
        sample=groups['recall'][i]
        # No original answers, notes, confidence values, or hidden graph.
        event=record(i,'observation',dict(observed=sample['observed'],
                     target=sample['target'],fact=sample['facts'][0]),
                     base['actor'],seed)
        bundle.append(event)
    return dict(version=3,seed=seed,n=n,items=bundle),base,trace


def read_events(bundle,seed,n):
    require((bundle['version'],bundle['seed'],bundle['n'])==(3,seed,n),'wrong batch')
    require(len(bundle['items'])==3*n,'incomplete batch')
    for i,event in enumerate(bundle['items']):
        b=validate(event)['body']
        require(b['task']==str(i) and b['group']=='lens003' and
                b['content']['context']=='observation' and b['seed']==digest(dict(seed=seed)),
                'event out of scope')
        data=loads(b['content']['text'])
        obs,t=data['observed'],data['target']
        e,v=data['fact']
        require(type(v)==bool and e in PAIRS and t in PAIRS and e!=t and
                obs==sorted(set(obs)) and set(obs)<=PAIRS-{e,t} and 6<=len(obs)<=10,
                'invalid observation')
        compatible(dict(observed=obs,facts=[[e,v]]))
        yield event['id'],obs,t,[e,v]


def prompt(obs,t,fact=None):
    return dict(task=TASK,observed=obs,target=t,options=[],
                facts=[] if fact is None else [fact],votes=[])


def trial(bundle,seed,n,adapter=None,off=(),scenario='mixed'):
    from lens import cases
    entries=list(read_events(bundle,seed,n))
    log=[]
    rng=random.Random(seed+81927)
    used={(frozenset(obs),t) for _,obs,t,_ in entries}
    actor='external' if adapter else 'exact_solver'

    def visit(i,stage,p,truth,parents=()):
        a=ask(p,adapter) if adapter else reference(p)
        require(a.get('query') is None,'unexpected query')
        note=a.get('note') or ''
        require(type(note)==str and len(note)<=2000,'invalid note')
        v=[a['confidence'] if a['verdict']==x else (1-a['confidence'])/2
           for x in ('yes','no','unknown')]
        event=record(i,stage,dict(prompt=p,response=a),actor,seed,parents)
        row=dict(case=i,stage=stage,answer=a['verdict'],vector=v,event=event,
                 expected=truth,**score(a,truth))
        log.append(row)
        return row,note.strip()

    def probes(stage):
        for i,(_,obs,t) in enumerate(cases(rng,n,used)):
            p=prompt(sorted(obs),t)
            visit(i,stage,p,classify(compatible(p),t))

    probes('before')
    for i,(parent,obs,t,fact) in enumerate(entries):
        symbol=pack(*fact)
        received,history=channel(symbol,1009*seed+i,off,scenario)
        delivered=unpack(received)
        status='pending' if delivered is None else 'faithful' if delivered==fact else 'corrupted'
        # Recipient knows the requested edge, not its truth value.
        if delivered and (delivered[0]!=fact[0] or not any(
                (delivered[0] in g)==delivered[1] for g in compatible(prompt(obs,t)))):
            delivered=None
            status='rejected'
        p0,p2,p3=prompt(obs,t),prompt(obs,t,fact),prompt(obs,t,delivered)
        y0,y2=[classify(compatible(p),t) for p in (p0,p2)]
        arms=[('unaided',p0,y0),('direct002',p2,y2),('lens003',p3,y2 if delivered else y0)]
        rng.shuffle(arms)
        rows={}
        for tag,p,y in arms:
            row,note=visit(i,tag,p,y,() if tag=='unaided' else (parent,))
            rows[tag]=(row,note)
            row['resolved']=int(y0=='unknown' and y2!='unknown' and
                                row['answer']==y2 and bool(p['facts']))
            row['opportunity']=int(y0=='unknown' and y2!='unknown')
        orig=rows['unaided'][0]
        for tag in ('direct002','lens003'):
            row,note=rows[tag]
            sim=affinity(distance(orig['vector'],row['vector']),12)
            row['affinity']=sim
            row['icoer']=textual_icoer(note,sim) if note else None
        rows['lens003'][0].update(status=status,history=history)
    probes('after')
    groups={stage:sorted([r for r in log if r['stage']==stage],key=lambda r:r['case'])
            for stage in ('before','unaided','direct002','lens003','after')}
    stats={}
    for stage,rows in groups.items():
        notes=[r['icoer'] for r in rows if r.get('icoer') is not None]
        stats[stage]=dict(count=len(rows),accuracy=mean(r['correct'] for r in rows),
                          brier=mean(r['brier'] for r in rows),
                          overclaim=sum(r['overclaim'] for r in rows),
                          resolutions=sum(r.get('resolved',0) for r in rows),
                          icoer_n=len(notes),icoer=mean(notes) if notes else None)
    counts=Counter(r['status'] for r in groups['lens003'])
    comparisons={}
    for name in ['unaided','direct002']:
        pairs=list(zip(groups[name],groups['lens003']))
        comparisons[name]=dict(changed=sum(a['answer']!=b['answer'] for a,b in pairs),
                               gains=sum(a['correct']<b['correct'] for a,b in pairs),
                               losses=sum(a['correct']>b['correct'] for a,b in pairs))
    return dict(version='003',seed=seed,n=n,actor=actor,scenario=scenario,
                disabled=sorted(off),metrics=stats,channel=dict(counts),
                opportunities=sum(r['opportunity'] for r in groups['lens003']),
                comparisons=comparisons,delta=stats['after']['accuracy']-stats['before']['accuracy']),log


def save(path,data):
    with path.open('x',encoding='utf8') as f:
        json.dump(data,f,ensure_ascii=False,allow_nan=False,indent=2)


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--seed',type=int,default=2812)
    cli.add_argument('--n',type=int,default=1)
    cli.add_argument('--passes',type=int,default=1)
    cli.add_argument('--out',default='runs/lens003')
    cli.add_argument('--donor',help='manual or adapter.py')
    cli.add_argument('--recipient',help='manual or adapter.py')
    cli.add_argument('--export',action='store_true')
    cli.add_argument('--donor-only',action='store_true')
    cli.add_argument('--memory',type=Path,help='reuse a local exchange JSON')
    cli.add_argument('--off',type=int,nargs='+',choices=range(1,16),default=[])
    cli.add_argument('--scenario',choices=MODES,default='mixed')
    args=cli.parse_args()
    if not 1<=args.n<=500 or args.passes<1 or (args.memory and (
        args.donor or args.donor_only or args.passes!=1 or args.export)):
        cli.error('check n, passes and memory flags')
    if args.donor_only and args.recipient:
        cli.error('donor only cannot run recipient')
    root=Path(args.out)
    root.mkdir(parents=True,exist_ok=False)
    audit()
    for j in range(args.passes):
        seed=args.seed+j
        if args.memory:
            batch=loads(args.memory.read_text(encoding='utf8'))
        else:
            batch,base,trace=donor(seed,args.n,args.donor)
            save(root/f'private-donor-{j}.json',trace)
            save(root/f'summary-donor-{j}.json',base)
            if args.export or args.donor_only:
                save(root/f'exchange-{j}.json',batch)
            if args.donor_only:
                print(json.dumps(base))
                continue
        result,trace=trial(batch,seed,args.n,args.recipient,set(args.off),args.scenario)
        result['source']='imported' if args.memory else base['actor']
        save(root/f'private-recipient-{j}.json',trace)
        save(root/f'summary-recipient-{j}.json',result)
        print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
