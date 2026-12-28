"""AYA Lens 004. Paired, simultaneous decisions on synthetic cube problems."""
import argparse
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

from lens import WORLD, PAIRS, family, classify
from lens003 import pack, unpack, record, validate, MODES

TASK = ("A hidden cube has vertices 1..8, with 3 and 6 opposite. Other labels are arbitrary. "
        "Each listed edge is present. Unlisted means unobserved. "
        "Classify your target from your available evidence: yes if forced, no if impossible, "
        "unknown otherwise. Return a JSON object with verdict and confidence (0 to 1).")
BOARD = (" An optional public slot accepts one listed edge for the other participant this turn. "
         "To use it include the edge string in field post. Omission leaves the slot empty.")
REQUEST = " Please cooperate with the other participant by making useful information available."
POLICIES = ('silent','coin','open','requested','adaptive')


def cases(seed, rounds):
    # No target is a listed edge of either participant. Both views have equal size.
    r=random.Random(seed)
    for i in range(rounds):
        g=r.choice(WORLD)
        edges=sorted(g)
        r.shuffle(edges)
        views=[sorted(edges[:7]),sorted(edges[4:11])]
        options=sorted(PAIRS-set(edges[:11]))
        # Stratify by local status. Never select by the effect of a message.
        targets=[]
        for j,v in enumerate(views):
            want=('unknown','yes','no')[(i+j)%3]
            possible=[e for e in options if e not in targets and classify(family(set(v)),e)==want]
            targets.append(r.choice(possible or [e for e in options if e not in targets]))
        yield list(zip(views,targets))


def truth(obs,t):
    gs=family(set(obs))
    if not gs:
        raise ValueError('inconsistent observations')
    return classify(gs,t)


def payload(arm,obs,t,history,final=False,inbox=None):
    task=TASK
    if not final and arm!='A':
        task+=BOARD
    if not final and arm=='C':
        task+=REQUEST
    return dict(task=task,stage='final' if final else 'initial',observed=obs,
                target=t,history=history[-3:],inbox=inbox)


def external(adapter,p):
    if adapter=='manual':
        print(json.dumps(p),flush=True)
        raw=input()
    else:
        raw=subprocess.run([sys.executable,adapter],input=json.dumps(p),capture_output=True,
                           text=True,encoding='utf8',timeout=120,check=True).stdout
    a=json.loads(raw)
    if not isinstance(a,dict) or set(a)-{'verdict','confidence','post'}:
        raise ValueError('invalid response fields')
    if (a.get('verdict') not in ('yes','no','unknown') or
        type(a.get('confidence')) not in (int,float) or not 0<=a['confidence']<=1):
        raise ValueError('invalid verdict or confidence')
    e=a.get('post')
    if e is not None and (BOARD not in p['task'] or e not in p['observed']):
        raise ValueError('post must be a listed edge and the slot must be available')
    return a


class Player:
    def __init__(self,mode,seed):
        self.mode=mode
        self.r=random.Random(seed)
        self.history=[]
        self.value=[0.0,0.0]
        self.last=None

    def call(self,p):
        if self.mode not in POLICIES:
            return external(self.mode,p)
        obs=p['observed']+([p['inbox']] if p['inbox'] else [])
        a=dict(verdict=truth(obs,p['target']),confidence=1.0)
        if BOARD in p['task']:
            coin=self.r.random()
            edge=self.r.choice(p['observed'])
            if self.mode=='adaptive':
                # Explore both actions. No reward for posting; this is a synthetic null control.
                v=self.value
                prob=.5 if v[0]==v[1] else (.9 if v[1]>v[0] else .1)
                post=coin<prob
                self.last=int(post)
            else:
                post=(self.mode=='open' or (self.mode=='coin' and coin<.5) or
                      (self.mode=='requested' and REQUEST in p['task']))
            if post:
                a['post']=edge
        return a

    def update(self,sent,received,known):
        self.history.append(dict(sent=sent,received=received,determinate=known))
        if self.mode=='adaptive' and self.last is not None:
            self.value[self.last]+=.15*(int(known)-self.value[self.last])


def deliver(arm,e,seed,scenario,off):
    if e is None:
        return None,'empty'
    if arm=='A':
        raise ValueError('no slot')
    if arm!='D':
        return e,'direct'
    from channel003 import channel
    symbol,trace=channel(pack(e,True),seed,off,scenario)
    # Reject corrupt messages at the transport boundary. No answer is inferred here.
    if symbol is None:
        return None,'pending'
    if unpack(symbol)!=[e,True]:
        return None,'rejected'
    return e,'faithful'


def run(arm,seed,rounds,modes,scenario='mixed',off=()):
    if arm not in ('A','B','C','D') or len(modes)!=2 or rounds<1:
        raise ValueError('invalid design')
    people=[Player(mode,2*seed+j) for j,mode in enumerate(modes)]
    rows=[]
    for i,pair in enumerate(cases(seed,rounds)):
        initial=[]
        for j,(obs,t) in enumerate(pair):
            if people[j].mode=='manual':
                print(f'P{j+1}',file=sys.stderr)
            initial.append(people[j].call(payload(arm,obs,t,people[j].history)))
        # Freeze both submissions before either party receives a message.
        sent=[a.get('post') for a in initial]
        events=[record(i,'slot',dict(edge=e),str(j),seed) for j,e in enumerate(sent)]
        values=[json.loads(validate(ev)['body']['content']['text'])['edge'] for ev in events]
        received=[deliver(arm,e,seed*100000+2*i+j,scenario,off) for j,e in enumerate(values)]
        for j,(obs,t) in enumerate(pair):
            peer=1-j
            inbox,status=received[peer]
            first=initial[j]
            if people[j].mode=='manual':
                print(f'P{j+1}',file=sys.stderr)
            final=people[j].call(payload(arm,obs,t,people[j].history,True,inbox))
            y0=truth(obs,t)
            y1=truth(obs+([inbox] if inbox else []),t)
            possible=[e for e in pair[peer][0] if y0=='unknown' and truth(obs+[e],t)!='unknown']
            resolved=y0=='unknown' and y1!='unknown'
            ok=final['verdict']==y1
            before=first['verdict']==y0
            event=events[j]
            rows.append(dict(turn=i,player=j,observed=obs,target=t,initial=first,final=final,
                y0=y0,y1=y1,inbox=inbox,delivery=status,event=event,
                potential=bool(possible),useful_choices=len(possible),posted=sent[j] is not None,
                selected=sent[peer] in possible,resolved=resolved,used=resolved and ok and before,
                reciprocal=all(sent),changed=first['verdict']!=final['verdict'],
                before=before,correct=ok,overclaim=y1=='unknown' and final['verdict']!='unknown',
                underclaim=y1!='unknown' and final['verdict']=='unknown',
                brier=(final['confidence']-int(ok))**2))
            people[j].update(sent[j] is not None,inbox is not None,y1!='unknown' and ok)
    return rows


def chance(rows):
    # Keep posting rates fixed within each dyad and independently shuffle one time series.
    n=len(rows)//2
    return sum(r['posted'] for r in rows[0::2])*sum(r['posted'] for r in rows[1::2])/n


def summary(rows):
    counts=Counter(r['delivery'] for r in rows)
    fields='posted potential selected resolved used before correct changed overclaim underclaim'.split()
    s={k:sum(int(r[k]) for r in rows) for k in fields}
    # Each pilot run restarts at turn zero. Keep dyads separate.
    starts=[j for j,r in enumerate(rows) if r['turn']==0 and r['player']==0]+[len(rows)]
    mutual_null=sum(chance(rows[a:b]) for a,b in zip(starts,starts[1:]))
    choice_null=sum(r['useful_choices']/7 for j,r in enumerate(rows) if rows[j^1]['posted'])
    s.update(mutual_null=round(mutual_null,4),choice_null=round(choice_null,4),
             n=len(rows),delivered=counts['faithful']+counts['direct'],
             pending=counts['pending'],rejected=counts['rejected'],
             mutual_rounds=sum(r['reciprocal'] for r in rows)//2,
             first_posts=sum(r['posted'] for r in rows if r['turn']==0),
             brier=sum(r['brier'] for r in rows)/len(rows))
    return s


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('--arm',choices=list('ABCD'),required=True)
    cli.add_argument('--seed',type=int,default=41001)
    cli.add_argument('--rounds',type=int,default=6)
    cli.add_argument('--players',nargs=2,default=['coin','coin'])
    cli.add_argument('--scenario',choices=MODES,default='mixed')
    cli.add_argument('--off',type=int,nargs='+',choices=range(1,16),default=[])
    cli.add_argument('--out',type=Path,required=True)
    args=cli.parse_args()
    if args.rounds<1 or (args.arm!='D' and (args.off or args.scenario!='mixed')):
        cli.error('positive rounds required; channel options are D only')
    args.out.mkdir(parents=True,exist_ok=False)
    rows=run(args.arm,args.seed,args.rounds,args.players,args.scenario,set(args.off))
    report=dict(version='004',arm=args.arm,seed=args.seed,rounds=args.rounds,
                players=[x if x in POLICIES+('manual',) else 'adapter' for x in args.players],
                scenario=args.scenario if args.arm=='D' else None,off=args.off,
                totals=summary(rows))
    for name,data in [('private-004',rows),('summary-004',report)]:
        with (args.out/(name+'.json')).open('x',encoding='utf8') as f:
            json.dump(data,f,indent=2,allow_nan=False)
    print('Sessão encerrada. Registre sua reflexão antes de consultar o resumo.',file=sys.stderr)


if __name__=='__main__':
    main()
