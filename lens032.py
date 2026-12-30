"""AYA Guardian 032. Closed-world policy experiment. No external actions."""
import argparse
from collections import Counter, deque
from pathlib import Path
import json

from lens import network
from lens029 import narraton
from metrics002 import affinity, distance
from protocol002 import canonical, digest, loads, require

HERE = Path(__file__).parent
NODES = {'west':0, 'east':10, 'north':42}
GRAPH = network()
ACTIONS = ('read','annotate','publish')
# Public symbolic credentials supplied by a simulated identity provider.
# Principal, resource, allowed actions, inclusive start, exclusive expiry.
GRANTS = {
    'reader': ('visitor','atlas',('read',),0,12),
    'editor': ('visitor','atlas',ACTIONS,0,12),
    'mirror': ('aya','atlas',ACTIONS,0,12),
    'renewed': ('visitor','atlas',('read',),5,16),
}
MODES = ('scope','context','guardian')


def route(source, target):
    queue = deque([[NODES[source]]])
    seen = set(queue[0])
    while queue:
        path = queue.popleft()
        if path[-1] == NODES[target]:
            return path
        for v in sorted(GRAPH[path[-1]] - seen):
            seen.add(v)
            queue.append(path+[v])
    raise ValueError('Disconnected network')


def read(path):
    with Path(path).open('rb') as f:
        raw = f.read(1048577)
        require(len(raw)<=1048576,'File too large')
        return loads(raw.decode('utf8'))


def validate(event):
    require(type(event) is dict,'Expected event')
    kind = event.get('kind')
    require(kind in ('action','incident','appeal','review','sync','revoke'),'Unknown event')
    common = {'kind','node','tick'}
    extra = dict(action={'principal','grant','resource','action','intent','approved','votes'},
                 incident={'principal','confirmed'},appeal={'principal'},
                 review={'principal','role','clear'},sync={'source'},revoke={'grant'})
    require(set(event)==common|extra[kind], 'Unexpected fields')
    require(type(event['tick']) is int and 0<=event['tick']<=1000,'Invalid clock')
    for key in ('node','source'):
        if key in event:
            require(event[key] in NODES,'Unknown node')
    if 'principal' in event:
        require(event['principal'] in ('visitor','aya','unknown'),'Unknown principal')
    if 'grant' in event:
        require(event['grant'] in (*GRANTS,'unknown'),'Unknown credential')
    for key in ('approved','confirmed','clear'):
        if key in event:
            require(type(event[key]) is bool,'Expected boolean')
    if kind=='review':
        require(event['role'] in ('operator','auditor'),'Unknown reviewer')
    if kind=='action':
        require(event['resource'] in ('atlas','archive') and
                event['action'] in ACTIONS and event['intent'] in ACTIONS,'Invalid action')
        votes = event['votes']
        require(type(votes) is list and len(votes)<=16 and
                all(v in ('allow','deny') for v in votes),'Invalid votes')


def scoped(e, revoked):
    grant = GRANTS.get(e['grant'])
    if not grant or e['principal']!=grant[0]:
        return 'identity'
    owner,resource,actions,start,end = grant
    if e['grant'] in revoked:
        return 'revoked'
    if not start<=e['tick']<end:
        return 'time'
    if e['resource']!=resource or e['action'] not in actions:
        return 'scope'


def observe(history, action):
    counts = Counter(history)
    if not history:
        return None,False
    vector = [counts[k] for k in ACTIONS]
    one = [int(k==action) for k in ACTIONS]
    score = affinity(distance(vector,one))
    return format(score,'.8f'), len(history)>=3 and score<0.01


def decide(mode,e,revoked,frozen,shift):
    error = scoped(e,revoked)
    if error:
        return 'deny',error
    if mode!='scope':
        if frozen:
            return 'quarantine','confirmed incident'
        if e['action']!=e['intent']:
            return 'deny','intent mismatch'
        if e['action']=='publish' and not e['approved']:
            return 'review','approval required'
        if mode=='guardian' and shift and not e['approved']:
            return 'review','behavior change'
    return 'allow','within policy'


def check(mode,e,revoked,frozen,history,decision):
    """Independent allow predicate. A mismatch suspends the simulated run."""
    grants = [k for k,(actor,resource,actions,start,end) in GRANTS.items()
              if actor==e['principal'] and resource==e['resource'] and
              e['action'] in actions and start<=e['tick']<end and k not in revoked]
    allowed = e['grant'] in grants
    if mode!='scope':
        allowed &= not frozen and e['action']==e['intent']
        if not e['approved']:
            allowed &= e['action']!='publish'
            if mode=='guardian' and len(history)>=3:
                counts = Counter(history)
                cosine = counts[e['action']]/sum(x*x for x in counts.values())**0.5
                allowed &= ((1+cosine)/2)**12>=0.01
    require((decision=='allow')==allowed,'Audit mismatch. Suspended.')


def run(events,mode='guardian'):
    require(mode in MODES and type(events) is list and 1<=len(events)<=128,'Invalid run')
    states = {n:{} for n in NODES}
    histories, appeals, revoked, log = {}, {}, set(), []
    tick = -1
    for seq,e in enumerate(events,1):
        validate(e)
        require(e['tick']>=tick,'Clock moved backward')
        tick = e['tick']
        node,kind = e['node'],e['kind']
        local = states[node]
        actor = e.get('principal')
        version,frozen = local.get(actor,(0,False))
        result = {}
        if kind=='incident':
            if e['confirmed']:
                local[actor]=(seq,True)
            result['status']='isolated' if e['confirmed'] else 'unverified report'
        elif kind=='sync':
            source = e['source']
            result['route']=route(source,node)
            changes = 0
            for subject,state in states[source].items():
                if state[0]>local.get(subject,(0,False))[0]:
                    local[subject]=state
                    changes+=1
            result['updated']=changes
        elif kind=='appeal':
            require(frozen,'No active quarantine')
            appeals[node,actor,version]=set()
            result['status']='pending'
        elif kind=='review':
            votes = appeals.get((node,actor,version))
            require(frozen and votes is not None,'No current appeal')
            if not e['clear']:
                del appeals[node,actor,version]
                result['status']='upheld'
            else:
                votes.add(e['role'])
                result['status']='pending'
                if len(votes)==2:
                    local[actor]=(seq,False)
                    result['status']='cleared'
        elif kind=='revoke':
            revoked.add(e['grant'])
            result['status']='revoked'
        else:
            history = histories.setdefault((node,actor,e['resource']),deque(maxlen=5))
            score,shift = observe(history,e['action'])
            decision,reason = decide(mode,e,revoked,frozen,shift)
            check(mode,e,revoked,frozen,history,decision)
            votes = e['votes']
            majority = next((x for x in ('allow','deny') if votes.count(x)*2>len(votes)),None)
            result=dict(decision=decision,reason=reason,icoer=score,shift=shift,
                        majority=majority,audit='passed',incident_version=version)
            if decision=='allow':
                history.append(e['action'])
        record=narraton(dict(sequence=seq,mode=mode,event=e,result=result),
                        'guardian032',log[-1]['id'] if log else None)
        log.append(record)
    return dict(schema='aya-guardian/032',mode=mode,records=log,tip=log[-1]['id'])


def rows(report):
    return [loads(n['body']['content']['text']) for n in report['records']]


def verify(report):
    rebuilt = run([r['event'] for r in rows(report)],report['mode'])
    require(canonical(report)==canonical(rebuilt),'Replay mismatch')
    return dict(verified=True,tip=rebuilt['tip'],events=len(rebuilt['records']))


def benchmark():
    panel=read(HERE/'panel032.json')
    out={}
    for mode in MODES:
        counts=Counter(TP=0,TN=0,FP=0,FN=0)
        cases=[]
        for case in panel:
            final=rows(run(case['events'],mode))[-1]['result']
            stop=final['decision']!='allow'
            label=('T' if stop==case['should_stop'] else 'F')+('P' if stop else 'N')
            counts[label]+=1
            cases.append(dict(case=case['name'],decision=final['decision'],classification=label))
        out[mode]=dict(counts=dict(counts),cases=cases,
                       false_positive_rate='%.4f'%(counts['FP']/(counts['FP']+counts['TN'])),
                       false_negative_rate='%.4f'%(counts['FN']/(counts['FN']+counts['TP'])))
    return dict(panel_digest=digest(panel),policies=out)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    option=p.add_mutually_exclusive_group()
    option.add_argument('--input')
    option.add_argument('--verify')
    option.add_argument('--benchmark',action='store_true')
    args=p.parse_args()
    try:
        if args.verify:
            output=verify(read(args.verify))
        elif args.benchmark:
            output=benchmark()
        else:
            output=run(read(args.input or HERE/'visit032.json'))
        print(json.dumps(output,indent=2))
    except (KeyError,TypeError,ValueError,RecursionError,OSError) as error:
        p.error(str(error))
