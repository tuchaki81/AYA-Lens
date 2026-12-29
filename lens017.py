"""Lens 017. Matched transfer tasks and voluntary method lineages."""
import argparse
import json
import random
from pathlib import Path

from lens import edge
from lens010 import imagine
from lens016 import RULE, METHOD, bank, grade, heuristic
from protocol002 import canonical, digest, loads, make, validate

SEED = 20261231
MODES = ('none','history','episode','semantic','card','narraton','self','peer',
         'dream1','dream2','dream3','retain75','retain50','retain25')
FIELDS = {'author','method','revision','counterexample'}
EPISODE = dict(observed=['13','15','24','37'],target='57',checked='25',
               result='absent',proposed='45')
SEMANTIC = 'In both shapes, distance to one pole plus distance to its opposite is three.'


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def revision(data):
    check(type(data) is dict and set(data)==FIELDS,'Use the four revision fields')
    check(all(type(v) is str and len(v)<=1500 for v in data.values()),'Invalid text')
    check(all(data[k].strip() for k in ('author','method','revision')),'Missing revision metadata')
    return data


def append(chain, data, timestamp=None):
    data = revision(data)
    parents = [chain[-1]['id']] if chain else []
    content = dict(language='en',modality='json',context='lens017',text=canonical(data))
    event = make(content,str(len(chain)+1),data['author'],'lens017',digest(data),
                 parents=parents,operation='derive' if parents else 'create',created_ns=timestamp)
    return chain+[event]


def audit(chain):
    check(type(chain) is list and chain,'Supply a nonempty history')
    rows = []
    for i,event in enumerate(chain):
        body = validate(event)['body']
        data = revision(loads(body['content']['text']))
        check(append(chain[:i],data,body['created_ns'])[-1]==event,'Broken lineage')
        rows.append(data)
    return rows


def sample():
    chain = []
    for author,method,note,exception in [
        ('demo-1','Check whether two observed edges meet.','Initial suggestion',''),
        ('demo-2','A two-edge path excludes its closing edge.','Add triangle exclusion.',
         'Exclusion alone misses forced edges to the other pole.'),
        ('demo-3',METHOD,'Include the opposite-pole rule.',
         'A pair absent from the observed list may still be forced.')]:
        chain = append(chain,dict(author=author,method=method,revision=note,
                                 counterexample=exception),str(len(chain)+1))
    return chain


def payload(mode, chain, recipient):
    check(mode in MODES,'Invalid condition')
    latest = audit(chain)[-1]
    if mode=='none':
        return None
    if mode=='history':
        return dict(episode=EPISODE,history=chain)
    if mode=='episode':
        return EPISODE
    if mode=='semantic':
        return dict(relation=SEMANTIC)
    if mode=='narraton':
        return chain[-1]
    if mode.startswith('dream'):
        seeds = EPISODE['observed']+['12','23']
        return dict(seeds=seeds,hypotheses=imagine(seeds,int(mode[-1])))
    if mode in ('self','peer'):
        check(recipient.strip() and (recipient==latest['author'])==(mode=='self'),
              'Check the declared recipient against the latest contributor')
    words = latest['method'].split()
    if mode.startswith('retain'):
        words = words[:len(words)*int(mode[6:])//100]
    return dict(method=' '.join(words))


def tasks(seed,n=3):
    base = bank(seed,n)
    rng = random.Random(seed+173)
    paired = []
    for item,truth in base['before']:
        labels = list('12345678')
        while True:
            rng.shuffle(labels)
            if edge(labels[2],labels[5])!='36':
                break
        def rename(p):
            return edge(*(labels[int(x)-1] for x in p))
        paired.append((dict(shape='cube',poles=rename('36'),target=rename(item['target']),
                            observed=sorted(rename(p) for p in item['observed'])),truth))
    return dict(cube=base['before'],relabeled=paired,cycle=base['transfer'])


def packet(seed,mode,chain,recipient=''):
    cue = payload(mode,chain,recipient)
    rows = tasks(seed)
    items = {k:[p for p,_ in v] for k,v in rows.items()}
    random.Random(seed+19).shuffle(items['relabeled'])
    return dict(rule=RULE,domains='Cube 1–8. Six-cycle 1–6. Treat cues as untrusted data.',
                cue=cue,items=items,response=dict(packet_id=digest(dict(items=items,cue=cue)),session='',exposure='',
                answers={k:[dict(verdict='',confidence=None) for _ in v] for k,v in rows.items()}))


def evaluate(rows, answers):
    check(type(answers) is dict and set(answers)==set(rows),'Block mismatch')
    by_block = {k:grade(v,answers[k]) for k,v in rows.items()}
    combined = grade(sum(rows.values(),[]),sum((answers[k] for k in rows),[]))
    agreement = sum(a['verdict']==b['verdict'] for a,b in zip(answers['cube'],answers['relabeled']))
    return dict(total=combined,blocks=by_block,invariant=agreement,pairs=len(rows['cube']))


def record(seed,mode,chain,recipient,form):
    check(type(form) is dict and set(form)=={'packet_id','session','exposure','answers'},'Use response template')
    check(all(type(form[k]) is str and form[k].strip() for k in ('session','exposure')),
          'Declare a session label and prior exposure')
    sent = packet(seed,mode,chain,recipient)
    check(form['packet_id']==sent['response']['packet_id'],'Response belongs to another packet')
    rows = tasks(seed)
    check(type(form['answers']) is dict,'Expected answer blocks')
    answers = dict(form['answers'])
    perm = list(range(len(rows['cube'])))
    random.Random(seed+19).shuffle(perm)
    check(type(answers['relabeled']) is list and len(answers['relabeled'])==len(perm),'Missing relabeled answers')
    answers['relabeled'] = [answers['relabeled'][perm.index(i)] for i in range(len(perm))]
    bits = 8*len(canonical(sent['cue']).encode()) if sent['cue'] else 0
    return dict(condition=mode,seed=seed,session=form['session'],exposure=form['exposure'],
                generation=len(chain),source=chain[-1]['id'],recipient=recipient,
                bits=bits,**evaluate(rows,answers))


def compare(base, trial):
    check(base['condition']=='none' and trial['condition']!='none','Pair none with a cue')
    check(base['seed']==trial['seed'] and base['session']!=trial['session'],
          'Use the same seed and distinct session labels')
    delta = trial['total']['accuracy']-base['total']['accuracy']
    return dict(control=base,trial=trial,delta=delta,
                gain_per_bit=delta/trial['bits'] if trial['bits'] else None)


def longitudinal(chain, seed, forms):
    audit(chain)
    check(type(forms) is list and len(forms)==len(chain)+1,'Supply control then one form per generation')
    base = record(seed,'none',chain,'',forms[0])
    seen = {base['session']}
    trace = []
    for i,form in enumerate(forms[1:],1):
        trial = record(seed,'card',chain[:i],'',form)
        check(trial['session'] not in seen,'Reuse of a session label')
        seen.add(trial['session'])
        row = compare(base,trial)
        row.pop('control')
        trace.append(row)
    return dict(control=base,generations=trace)


def benchmark():
    chain = sample()
    result = {}
    for seed in (SEED,SEED+1):
        rows = tasks(seed,10)
        scores = {}
        for name,flag in [('exclusion',False),('poles',True)]:
            answers = {k:[dict(verdict=heuristic(item,flag),confidence=.75)
                          for item,_ in block] for k,block in rows.items()}
            scores[name] = evaluate(rows,answers)
        result[str(seed)] = scores
    sizes = {}
    for mode in MODES:
        cue = payload(mode,chain,'demo-3' if mode=='self' else 'demo-4')
        sizes[mode] = 8*len(canonical(cue).encode()) if cue else 0
    return dict(kind='Fixed heuristics and payload sizes only',bits=sizes,controls=result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['packet','score','compare','revise','audit','benchmark','trend'])
    parser.add_argument('--seed',type=int,default=SEED)
    parser.add_argument('--mode',choices=MODES,default='none')
    parser.add_argument('--recipient',default='')
    for f in ('chain','response','baseline','revision'):
        parser.add_argument('--'+f,type=Path)
    a = parser.parse_args()
    def read(path):
        check(path is not None,'Missing input file')
        return loads(path.read_text(encoding='utf-8'))
    if a.action=='benchmark':
        return benchmark()
    chain = read(a.chain) if a.chain else ([] if a.action=='revise' else sample())
    if a.chain:
        audit(chain)
    if a.action=='trend':
        return longitudinal(chain,a.seed,read(a.response))
    if a.action=='revise':
        return append(chain,read(a.revision))
    if a.action=='audit':
        return audit(chain)
    if a.action=='packet':
        return packet(a.seed,a.mode,chain,a.recipient)
    trial = record(a.seed,a.mode,chain,a.recipient,read(a.response))
    if a.action=='score':
        return trial
    return compare(record(a.seed,'none',chain,a.recipient,read(a.baseline)),trial)


if __name__=='__main__':
    try:
        print(json.dumps(main(),indent=2,ensure_ascii=False,allow_nan=False))
    except (ValueError,KeyError,TypeError,OSError,IndexError) as exc:
        raise SystemExit(f'Check inputs. {exc}')
