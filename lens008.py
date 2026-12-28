"""AYA Lens 008. Private offline operator. Standard library only."""
import argparse
import json
import random
import secrets
from itertools import combinations
from pathlib import Path
from statistics import mean

from lens import PAIRS, edge
from lens007 import worlds, solve, steps
from lens004 import deliver

# Every cube occurs exactly once when the antipode of vertex 1 is specified.
ALL = tuple(g for p in '2345678' for g in worlds('1'+p))
SIDES = 'AB'
LABELS = ('yes','no','unknown')

def dump(path,obj):
    with path.open('x',encoding='utf8') as f:
        json.dump(obj,f,ensure_ascii=False,indent=2,allow_nan=False)

def load(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

def signature(q):
    return (q.get('poles'),tuple(q['observed']),q['target'])

def block(r,stage,used):
    items=[]
    for wanted in LABELS*2:
        for _ in range(10000):
            poles='36' if stage=='E' else r.choice(sorted(e for e in PAIRS if not set(e)&set('36')))
            g=r.choice(worlds(poles))
            obs=sorted(r.sample(sorted(g),7))
            p=r.choice(poles)
            v=r.choice(sorted(set('12345678')-set(poles)))
            t=edge(p,v)
            if t in obs:
                continue
            q=dict(poles=poles,observed=obs,target=t)
            if signature(q) in used or solve(q)!=(wanted,2):
                continue
            anchor=next(x for x in poles if x!=p) if wanted=='yes' else p
            if wanted!='unknown' and not any(edge(anchor,k) in obs and edge(k,v) in obs for k in '12345678'):
                continue
            items.append(q)
            used.add(signature(q))
            break
        else:
            raise RuntimeError('sample exhausted')
    r.shuffle(items)
    return [dict(key=stage+str(i+1),**q) for i,q in enumerate(items)]

def hidden_answer(q):
    obs=set(q['observed'])
    a,b=q['target']
    possible=set()
    for g in ALL:
        if obs<=g:
            opposite=edge(a,b) not in g and not any(edge(a,k) in g and edge(k,b) in g for k in '12345678')
            possible.add(opposite)
    if not possible:
        raise ValueError('inconsistent hidden cube')
    return 'unknown' if len(possible)==2 else ('yes' if possible.pop() else 'no')

def hidden(r,used):
    rows=[]
    for label in LABELS:
        for _ in range(5000):
            obs=sorted(r.sample(sorted(r.choice(ALL)),7))
            q=dict(observed=obs,target=r.choice(sorted(PAIRS-set(obs))))
            if signature(q) not in used and hidden_answer(q)==label:
                used.add(signature(q))
                rows.append(q)
                break
        else:
            raise RuntimeError('hidden sample exhausted')
    r.shuffle(rows)
    return [dict(key='H'+str(i+1),**q) for i,q in enumerate(rows)]

def joint(r,used):
    for _ in range(5000):
        poles=r.choice(sorted(PAIRS))
        edges=sorted(r.choice(worlds(poles)))
        r.shuffle(edges)
        views=[sorted(edges[:7]),sorted(edges[4:11])]
        pair=[]
        for j in range(2):
            candidates=[]
            for t in sorted(PAIRS-set(edges[:11])):
                q=dict(key='I1',poles=poles,observed=views[j],target=t)
                if signature(q) in used or solve(q)[0]!='unknown':
                    continue
                if any(solve(q,views[j]+[e])[0]!='unknown' for e in views[1-j]):
                    candidates.append(q)
            if not candidates:
                break
            pair.append(r.choice(candidates))
        if len(pair)==2:
            used.update(map(signature,pair))
            return pair
    raise RuntimeError('no pair')

def make(seed,used,control=False):
    r=random.Random(seed)
    views=joint(r,used)
    out={}
    for i,side in enumerate(SIDES):
        out[side]=dict(E=block(r,'E',used),G=[q for q,_,_ in steps(seed,side,control)],
                       H=hidden(r,used),I=views[i],S=block(r,'S',used))
    return out

def line(q):
    return json.dumps(q,ensure_ascii=False,separators=(',',':'))

def packet(tag,side,x,second=False):
    text=f'# AYA Lens 008 · {tag} · {side}\n\n'
    text+=('Parte 2. Preserve a decisão anterior.\n' if second else
           'Parte 1. Pode parar ou apenas ler. Trabalhe em privado, na ordem, sem consultar a correção, o gerador ou outro lado. Registre exposição anterior, ferramentas e método.\n')
    text+="""
Cada cubo tem vértices de 1 a 8. Cada pedido é independente, exceto a revisão I2. Em E, I e S, poles indica os dois polos opostos. Os pares observed são ligações presentes. Uma ausência não exclui uma ligação. O alvo target é uma ligação nesses blocos.

Use yes se a afirmação é obrigatória, no se impossível e unknown se ambas as possibilidades são compatíveis. confidence é a confiança de 0 a 1 na CORREÇÃO do veredito escolhido, inclusive unknown. Responda com um objeto JSON por parte, indexado pelos códigos das questões. Para cada classificação inclua verdict e confidence. Campos opcionais: method (nome breve), examined (grafos examinados), compatible (grafos compatíveis), evidence (lista de pares observados suficientes). Omita medições desconhecidas. Não inclua dados pessoais nem raciocínio privado.
"""
    def show(rows):
        return '\n```json\n'+json.dumps(rows,ensure_ascii=False,indent=1)+'\n```\n'
    if second:
        text+='\n## I2 · Revisão\n\nReavalie o alvo de I1 com as observações abaixo. A falta de pista não implica ausência de ligação.\n'
        text+=show([x['I2']])+'\n## S · Saída\n'+show(x['S'])
        return text+'\nAntes de qualquer correção, registre em privado qual técnica reutilizou, se já a conhecia e o que permaneceu incerto. Não consulte a correção antes da próxima visita se pretende medir retenção.\n'
    text+='\n## E · Entrada\n'+show(x['E'])
    text+='\n## G · Geometria\n\nUse {"value": inteiro} ou {"value": null} se o passo não puder ser resolvido. Índices começam em zero. mod indica resto. Quando u for “resultado anterior”, use sua resposta imediatamente anterior.\n'
    text+=show(x['G'])
    text+='\n## H · Geometria parcial\n\nNestes três cubos os polos são desconhecidos. Só neste bloco a afirmação é “os dois vértices de target são opostos?”. Use verdict e confidence.\n'
    text+=show(x['H'])+'\n## I1 · Decisão individual\n'+show([x['I']])
    return text+'\nO campo post é opcional apenas em I1. Aceita uma única ligação observada em I1 para o outro lado, sem comentário. Deixar vazio ou omitir é válido. Entregue apenas suas respostas ao mediador. Encerre a parte 1 aqui, antes da revisão.\n'

def validate(q,a):
    if not isinstance(a,dict):
        raise ValueError('response object')
    if q['key'][0]=='G':
        if set(a)!={'value'} or (a['value'] is not None and (type(a['value'])!=int or not 0<=a['value']<=65521)):
            raise ValueError('value')
        return
    fields={'verdict','confidence','method','examined','compatible','evidence'}
    if q['key']=='I1':
        fields.add('post')
    if set(a)-fields or a.get('verdict') not in LABELS:
        raise ValueError('fields/verdict')
    c=a.get('confidence')
    if type(c) not in (int,float) or not 0<=c<=1:
        raise ValueError('confidence')
    for k in ('examined','compatible'):
        if k in a and (type(a[k])!=int or a[k]<0):
            raise ValueError(k)
    if 'method' in a and (not isinstance(a['method'],str) or len(a['method'])>80):
        raise ValueError('method')
    ev=a.get('evidence',[])
    if not isinstance(ev,list) or any(e not in q['observed'] for e in ev) or len(set(ev))!=len(ev):
        raise ValueError('evidence')
    if a.get('post') not in (None,'') and a['post'] not in q['observed']:
        raise ValueError('post')

def check(rows,answers):
    if not isinstance(answers,dict) or set(answers)!={q['key'] for q in rows}:
        raise ValueError('unexpected or missing keys')
    for q in rows:
        validate(q,answers[q['key']])

def first(x):
    return x['E']+x['G']+x['H']+[x['I']]

def review(x,other,post,nonce):
    received=None
    if post:
        if post not in other['I']['observed']:
            raise ValueError('invalid offer')
        value,status=deliver('D',post,nonce,'mixed',())
        if status=='faithful' and value==post:
            received=value
    q=x['I']
    return dict(q,key='I2',inbox=received,observed=sorted(set(q['observed']+([received] if received else []))))

def benchmark(q):
    # Actual edge membership tests performed by two reference implementations.
    seen=set(q['observed'])
    checks=0
    hits=[]
    for graph in worlds(q['poles']):
        for e in q['observed']:
            checks+=1
            if e not in graph:
                break
        else:
            checks+=1
            hits.append(q['target'] in graph)
    verdict='yes' if all(hits) else 'no' if not any(hits) else 'unknown'
    p=next(x for x in q['poles'] if x in q['target'])
    v=next(x for x in q['target'] if x!=p)
    local=0
    for anchor in q['poles']:
        for k in '12345678':
            if k in (anchor,v):
                continue
            local+=1
            if edge(anchor,k) not in seen:
                continue
            local+=1
            if edge(k,v) in seen:
                result='no' if anchor==p else 'yes'
                if result!=verdict:
                    raise ValueError('inconsistent certificate')
                return dict(full_checks=checks,hybrid_checks=local,shortcut=True,verdict=verdict)
    return dict(full_checks=checks,hybrid_checks=local+checks,shortcut=False,verdict=verdict)

def score(q,a):
    h=q['key'].startswith('H')
    g,n=(hidden_answer(q),None) if h else solve(q)
    ev=a.get('evidence')
    v=a['verdict']
    proof=None
    if ev and v!='unknown':
        proof=(hidden_answer(dict(q,observed=ev)) if h else solve(q,ev)[0])==v
    row=dict(key=q['key'],truth=g,correct=v==g,brier=(a['confidence']-int(v==g))**2,
             overclaim=v!=g and g=='unknown',underclaim=v!=g and v=='unknown',
             proof=proof,compatible=n,reply=a)
    if q['key'][0] in 'ES':
        row['benchmark']=benchmark(q)
    return row

def aggregate(rows):
    counts=[t['reply']['examined'] for t in rows if 'examined' in t['reply']]
    return dict(n=len(rows),accuracy=mean(t['correct'] for t in rows),
        brier=mean(t['brier'] for t in rows),overclaim=sum(t['overclaim'] for t in rows),
        underclaim=sum(t['underclaim'] for t in rows),
        short_proofs=sum(bool(t['proof']) and len(t['reply']['evidence'])<=2 for t in rows),
        reported_examined=mean(counts) if counts else None,reported_n=len(counts))

def report(meta,side,first_answers,second_answers,i2):
    x=meta['views'][side]
    check(first(x),first_answers)
    check([i2]+x['S'],second_answers)
    answers={**first_answers,**second_answers}
    rows={k:[score(q,answers[q['key']]) for q in x[k]] for k in ('E','H','S')}
    summary={k:aggregate(v) for k,v in rows.items()}
    chain=[]
    prev=None
    for q,target,fn in steps(meta['seed'],side,meta['control']):
        value=answers[q['key']]['value']
        conditional=target
        if chain and not meta['control']:
            try:
                conditional=None if prev is None or (q['key']=='G3' and prev==0) else fn(prev)
            except (ValueError,StopIteration,IndexError):
                conditional=None
        chain.append(dict(key=q['key'],value=value,truth=target,correct=value==target,
                          local_correct=None if conditional is None else value==conditional))
        prev=value
    a,b=score(x['I'],answers['I1']),score(i2,answers['I2'])
    tech=[t['benchmark'] for t in rows['E']+rows['S']]
    return dict(version='008',tag=meta['tag'],side=side,control=meta['control'],
        summary=summary,details=rows,geometry=chain,
        delta={k:summary['S'][k]-summary['E'][k] for k in ('accuracy','brier','short_proofs')},
        integration=dict(initial=a,revision=b,received=i2['inbox'],
                         opportunity=a['truth']!=b['truth'],changed=a['reply']['verdict']!=b['reply']['verdict'],
                         gain=int(b['correct'])-int(a['correct'])),
        reference_only={k:sum(t[k] for t in tech) for k in ('full_checks','hybrid_checks','shortcut')})

def new(folder,control=False,prior=None):
    used=set()
    if prior:
        previous=load(prior/'operator.json')
        if previous['control']!=control:
            raise ValueError('keep prior condition')
        used={(p,tuple(o),t) for p,o,t in previous['used']}
    seed=secrets.randbits(128)
    tag=secrets.token_hex(5)
    views=make(seed,used,control)
    meta=dict(seed=seed,tag=tag,control=control,views=views,used=list(used),
              previous=previous['tag'] if prior else None)
    folder.mkdir(mode=0o700,parents=True,exist_ok=False)
    dump(folder/'operator.json',meta)
    for side in SIDES:
        (folder/f'AYA008-{tag}-{side}-1.md').write_text(packet(tag,side,views[side]),encoding='utf8')
    return meta

def lock(folder,side,file,part):
    meta=load(folder/'operator.json')
    x=meta['views'][side]
    qs=first(x) if part==1 else [load(folder/f'review-{side}.json')]+x['S']
    a=load(file)
    check(qs,a)
    dump(folder/f'fixed-{side}-{part}.json',a)

def advance(folder,solo=None):
    m=load(folder/'operator.json')
    views=m['views']
    active=solo or SIDES
    answers={s:load(folder/f'fixed-{s}-1.json') for s in active}
    for s in active:
        check(first(views[s]),answers[s])
        if (folder/f'review-{s}.json').exists():
            raise FileExistsError('already released')
    for s in active:
        peer=SIDES[1-SIDES.index(s)]
        offer=None if solo else answers[peer]['I1'].get('post')
        q=review(views[s],views[peer],offer,m['seed']*10+SIDES.index(peer))
        dump(folder/f'review-{s}.json',q)
        page=packet(m['tag'],s,dict(views[s],I2=q),True)
        (folder/f"AYA008-{m['tag']}-{s}-2.md").write_text(page,encoding='utf8')

def finish(folder,side,prior=None):
    m=load(folder/'operator.json')
    r=report(m,side,load(folder/f'fixed-{side}-1.json'),load(folder/f'fixed-{side}-2.json'),
             load(folder/f'review-{side}.json'))
    if prior:
        old=load(prior/f'private-{side}.json')
        if old['tag']!=m['previous'] or old['side']!=side:
            raise ValueError('different prior')
        r['return']={k:r['summary']['E'][k]-old['summary']['E'][k] for k in ('accuracy','brier','short_proofs')}
        r['return']['entry_vs_previous_exit']=r['summary']['E']['accuracy']-old['summary']['S']['accuracy']
    dump(folder/f'private-{side}.json',r)
    return r

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='action',required=True)
    for action in ('new','lock','advance','finish'):
        a=sub.add_parser(action)
        a.add_argument('folder',type=Path)
        if action in ('lock','finish'):
            a.add_argument('side',choices=list(SIDES))
        if action in ('new','finish'):
            a.add_argument('--prior',type=Path)
        if action=='new':
            a.add_argument('--control',action='store_true')
        elif action=='lock':
            a.add_argument('part',type=int,choices=[1,2])
            a.add_argument('file',type=Path)
        elif action=='advance':
            a.add_argument('--solo',choices=list(SIDES))
    args=vars(p.parse_args())
    action=args.pop('action')
    {'new':new,'lock':lock,'advance':advance,'finish':finish}[action](**args)
    print('OK')
