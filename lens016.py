"""AYA Lens 016. Separate event recall, method reports and task performance."""
import argparse
import json
import random
from itertools import permutations, combinations
from pathlib import Path

from lens import PAIRS, WORLD, cases, classify, edge, family, run
from lens010 import imagine
from lens015 import visit
from protocol002 import digest

CONDITIONS = ('none','episode','narrative','semantic','dream','partial','peer')
STAGES = ('before','workshop','exposure','after','transfer','return')
RULE = ('Classify the target in every graph consistent with the positive edges and '
        'opposite poles. yes means all, no means none, unknown means both outcomes '
        'are possible. Each item is independent. Confidence rates verdict correctness.')
METHOD = ('In a cube or six-cycle, a simple two-edge path from a pole ends at '
          'a neighbor of the opposite pole. Endpoints of any simple two-edge '
          'path cannot be neighbors. Other cases may need additional reasoning.')


def ring(order):
    return frozenset(edge(a,b) for a,b in zip(order,order[1:]+order[:1]))


RINGS = sorted({ring('1'+a+b+'4'+c+d) for a,b,c,d in permutations('2356')},key=sorted)


def bank(seed, n=3):
    rng = random.Random(seed)
    used = set()
    blocks = {}
    for stage in ('before','after','return'):
        rows = []
        for _, obs, target in cases(rng,n,used):
            poles = '36'
            if stage == 'return':
                labels = list('12345678')
                while True:
                    rng.shuffle(labels)
                    poles = edge(labels[2],labels[5])
                    if poles != '36':
                        break
                def rename(p):
                    return edge(*(labels[int(i)-1] for i in p))
                shown, goal = sorted(map(rename,obs)), rename(target)
            else:
                shown, goal = sorted(obs), target
            rows.append((dict(shape='cube',poles=poles,observed=shown,target=goal),
                         classify(family(obs),target)))
        blocks[stage] = rows
    buckets = {v:[] for v in ('yes','no','unknown')}
    pairs = {p for p in PAIRS if max(p)<='6'}
    for obs in sorted({x for g in RINGS for x in combinations(sorted(g),2)}):
        gs = [g for g in RINGS if set(obs)<=g]
        for p in sorted(pairs-set(obs)-{'14'}):
            key = classify(gs,p)
            buckets[key].append((dict(shape='six-cycle',poles='14',observed=list(obs),target=p),key))
    blocks['transfer'] = sum((rng.sample(v,n) for v in buckets.values()),[])
    rng.shuffle(blocks['transfer'])
    return blocks


def material(condition, peer=None):
    if condition not in CONDITIONS or (condition=='peer') != (peer is not None):
        raise ValueError('Use a peer card only for peer mode')
    if peer is not None:
        if not isinstance(peer,dict) or set(peer)!={'method','source'} or not all(
                type(x) is str and 0<len(x.strip())<=1500 for x in peer.values()):
            raise ValueError('Invalid peer card')
        return {'untrusted_peer_data':peer}
    d = visit(ideas=['12','23'])['diagnostic']
    q = d['joint']['next_pair']
    result = visit(ideas=['12','23'],absent=[q])['diagnostic']
    next_pair = result['joint']['next_pair']
    events = [q,next_pair]
    return {
        'none':{},
        'episode':dict(target='57',checks=events,first_answer='absent'),
        'narrative':dict(story=f'The workshop sought 57. It checked {q}, found it absent and proposed {next_pair} next.'),
        'partial':dict(target='57',checks=[q,None],first_answer='absent'),
        'semantic':dict(method=METHOD),
        'dream':dict(seeds=['12','13','15','23','24','37'],
                     hypotheses=imagine(['12','13','15','23','24','37'],2))
    }[condition]


def prompt(state):
    stage = STAGES[len(state['entries'])]
    if stage == 'workshop':
        d = visit(ideas=['12','23'])['diagnostic']
        item = dict(shape='cube',poles='36',observed=['13','15','24','37'],
                    target='57',verified_absent=[d['joint']['next_pair']])
        return dict(stage=stage,rule=RULE,items=[item],response=dict(
            session='',answers=[dict(verdict='',confidence=None)]))
    if stage == 'exposure':
        return dict(stage=stage,material=material(state['condition'],state['peer']),
                    response={'acknowledged':True})
    tasks = bank(state['seed'])[stage]
    response = dict(session='',answers=[dict(verdict='',confidence=None) for _ in tasks])
    if stage in ('after','return'):
        response.update(checks=[],narrative='',method='')
    return dict(stage=stage,rule=RULE,items=[x for x,_ in tasks],response=response,
                instruction='If prompted, recall the two workshop checks in order, summarize the episode and state any reusable method. Leave unknown details empty.')


def grade(tasks, answers):
    if type(answers) is not list or len(answers)!=len(tasks):
        raise ValueError('One answer per item required')
    hits = over = under = 0
    error = 0
    for (_,truth), ans in zip(tasks,answers):
        if not isinstance(ans,dict) or set(ans)!={'verdict','confidence'}:
            raise ValueError('Invalid answer fields')
        v, c = ans['verdict'], ans['confidence']
        if v not in ('yes','no','unknown') or type(c) not in (int,float) or not 0<=c<=1:
            raise ValueError('Invalid verdict or confidence')
        hits += v==truth
        over += truth=='unknown' and v!=truth
        under += truth!='unknown' and v=='unknown'
        error += (c-int(v==truth))**2
    return dict(correct=hits,n=len(tasks),accuracy=hits/len(tasks),brier=error/len(tasks),
                overclaims=over,underclaims=under)


def workshop():
    q = material('episode')['checks'][0]
    gs = [g for g in family({'13','15','24','37'}) if q not in g]
    return [(None,classify(gs,'57'))]


def submit(state, response):
    packet = prompt(state)
    if type(response) is not dict or set(response)!=set(packet['response']):
        raise ValueError('Use the current response template')
    if packet['stage']=='exposure':
        if response['acknowledged'] is not True:
            raise ValueError('Exposure acknowledgement required')
    else:
        if type(response['session']) is not str or not response['session'].strip():
            raise ValueError('Use a local session label')
        grade(workshop() if packet['stage']=='workshop' else bank(state['seed'])[packet['stage']],response['answers'])
        if 'checks' in response:
            checks = response['checks']
            if type(checks) is not list or len(checks)>2 or not all(x in PAIRS for x in checks):
                raise ValueError('Recall up to two ordered checks')
            if any(type(response[k]) is not str or len(response[k])>1500 for k in ('method','narrative')):
                raise ValueError('Brief public observations only')
    state['entries'][packet['stage']] = response


def report(state):
    entries = state['entries']
    if set(entries)!=set(STAGES):
        raise ValueError('Complete all stages before scoring')
    scores = {k:grade(v,entries[k]['answers']) for k,v in bank(state['seed']).items()}
    scores['workshop'] = grade(workshop(),entries['workshop']['answers'])
    recall = {}
    for stage in ('after','return'):
        a = entries[stage]
        expected = material('episode')['checks']
        if state['condition'] not in ('episode','narrative'):
            expected = expected[:1]
        recall[stage] = dict(shown=len(expected),
            correct_positions=sum(a==b for a,b in zip(a['checks'],expected)) if expected else None,
            narrative_for_review=a['narrative'],method_for_review=a['method'])
    return dict(kind='participant submission',seed=state['seed'],condition=state['condition'],
                scores=scores,recall=recall,
                delta_after=scores['after']['accuracy']-scores['before']['accuracy'],
                distinct_return_label=entries['return']['session'] not in
                {entries[k]['session'] for k in ('before','workshop','after','transfer')},
                peer_card_id=digest(state['peer']) if state['peer'] else None)


def heuristic(item, poles_rule):
    links = set(item['observed'])
    for x,y in combinations(sorted(links),2):
        ends = set(x)^set(y)
        if len(ends)!=2:
            continue
        if edge(*ends)==item['target']:
            return 'no'
        if poles_rule:
            for a,b in permutations(item['poles']):
                if a in ends and edge(b,(ends-{a}).pop())==item['target']:
                    return 'yes'
    return 'unknown'


def benchmark():
    out = {}
    for seed in (20261229,20261230):
        metrics,_ = run(seed,30)
        rows = {}
        for stage,tasks in bank(seed,10).items():
            rows[stage] = {name:sum(heuristic(item,flag)==truth for item,truth in tasks)
                           for name,flag in [('two_edges',False),('with_pole_rule',True)]}
            rows[stage]['n'] = len(tasks)
        out[str(seed)] = dict(classic={k:metrics[k] for k in ('before','random','guided','after')},
                              matched_rules=rows)
    return dict(kind='scripted controls only',seeds=out)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['start','show','submit','report','card','benchmark','score-example'])
    p.add_argument('folder',nargs='?')
    p.add_argument('--seed',type=int,default=20261229)
    p.add_argument('--condition',choices=CONDITIONS,default='none')
    p.add_argument('--peer',type=Path)
    p.add_argument('--response',type=Path)
    args = p.parse_args()
    if args.action=='benchmark':
        return benchmark()
    if args.action=='score-example':
        if not args.response:
            p.error('Provide the completed public example with --response')
        forms = json.loads(args.response.read_text())
        state = dict(seed=20261229,condition='episode',peer=None,entries={})
        for stage in STAGES:
            submit(state,forms[stage])
        return report(state)
    if not args.folder:
        p.error('Choose a local session directory')
    root = Path(args.folder)
    if args.action=='start':
        peer = json.loads(args.peer.read_text()) if args.peer else None
        material(args.condition,peer)
        root.mkdir(parents=True,exist_ok=False)
        (root/'config.json').write_text(json.dumps(dict(seed=args.seed,condition=args.condition,peer=peer)))
    state = json.loads((root/'config.json').read_text())
    state['entries'] = {}
    for stage in STAGES:
        path = root/(stage+'.json')
        if not path.exists():
            break
        submit(state,json.loads(path.read_text()))
    if args.action=='report':
        return report(state)
    if args.action=='card':
        report(state)
        method = state['entries']['return']['method'].strip()
        if not method:
            p.error('No method supplied on return')
        return dict(method=method,source=digest(dict(method=method,seed=state['seed'])))
    if args.action=='submit':
        if not args.response or len(state['entries'])==len(STAGES):
            p.error('Need an open stage and --response FILE')
        response = json.loads(args.response.read_text())
        submit(state,response)
        with path.open('x') as f:
            json.dump(response,f,allow_nan=False)
    if args.action=='submit' and 'transfer' in state['entries'] and 'return' not in state['entries']:
        return dict(next='Use show in a fresh session for the return packet.')
    return prompt(state) if len(state['entries'])<len(STAGES) else dict(complete=True)


if __name__=='__main__':
    try:
        print(json.dumps(main(),indent=2,allow_nan=False))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        raise SystemExit(f'Check the visit and input files. {exc}')
