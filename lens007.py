"""AYA 007. Offline evaluations with explicit, optional edge relay."""
import argparse
import json
import random
import subprocess
import sys
from pathlib import Path
from statistics import mean
from itertools import combinations
from functools import lru_cache
from lens import WORLD, edge, network, route, family, classify
from lens002 import transport
from lens006 import pair, receive
import geometry003 as geo

SEEDS=(81008,81128)
RULE=('Cada cubo é independente. Os polos indicados são opostos. Só há arestas positivas. '
      'Ausência não exclui. Classifique o alvo como yes se obrigatório, no se impossível, '
      'unknown se ambos são possíveis. Responda com verdict e confidence entre 0 e 1. '
      'São opcionais method (nome curto da técnica), graphs (quantidade de grafos examinados) '
      'e evidence (lista dos pares observados que bastam para a conclusão).')
DATA=json.loads(Path(__file__).with_name('dcd002.json').read_text())

@lru_cache(None)
def worlds(poles):
    mapping=dict(zip('36124578',poles+''.join(sorted(set('12345678')-set(poles)))))
    return [frozenset(edge(mapping[a],mapping[b]) for a,b in g) for g in WORLD]

def solve(q,obs=None):
    seen=set(q['observed'] if obs is None else obs)
    gs=[g for g in worlds(q['poles']) if seen<=g]
    return classify(gs,q['target']),len(gs)

def blocks(seed,side):
    r=random.Random(seed*10+int(side=='B'))
    used=set()
    for phase in ('E','S'):
        items=[]
        for wanted in ['yes','no','unknown']*2:
            for _ in range(5000):
                obs=sorted(r.sample(sorted(r.choice(WORLD)),7))
                gs=family(set(obs))
                if len(gs)!=2 or tuple(obs) in used:
                    continue
                opts=[]
                for p in '36':
                    for v in '124578':
                        t=edge(p,v)
                        if t in obs or classify(gs,t)!=wanted:
                            continue
                        anchor=('6' if p=='3' else '3') if wanted=='yes' else p
                        if wanted=='unknown' or any(edge(anchor,b) in obs and edge(b,v) in obs for b in '12345678'):
                            opts.append(t)
                if opts:
                    break
            else:
                raise RuntimeError('sample exhausted')
            used.add(tuple(obs))
            labels='12345678' if phase=='E' else ''.join(r.sample('12345678',8))
            while phase=='S' and ('3' in labels[2]+labels[5] or '6' in labels[2]+labels[5]):
                labels=''.join(r.sample('12345678',8))
            def remap(e):
                return edge(*(labels[int(x)-1] for x in e))
            items.append(dict(poles=remap('36'),observed=sorted(map(remap,obs)),target=remap(r.choice(opts))))
        random.Random(f'{seed}-{side}-{phase}').shuffle(items)
        yield [dict(key=phase+str(i+1),**q) for i,q in enumerate(items)]

def chain(seed,side):
    r=random.Random(seed*3+int(side=='B'))
    g=r.choice(WORLD)
    ns=lambda a: sorted(v for v in '12345678' if v!=a and edge(a,v) in g)
    known=r.sample(ns('3'),2)
    x=next(v for v in ns('3') if v not in known)
    obs=sorted([edge('3',v) for v in known])
    # Supply a two-edge path to the missing vertex, without giving the rule.
    b=r.choice([v for v in ns(x) if v!='3'])
    obs.extend([edge('6',b),edge(x,b)])
    if classify(family(set(obs)),edge('3',x))!='yes':
        raise ValueError('invalid core')
    order=[0,4,1,2,3]
    cubes=[sorted(geo.CUBES[i]) for i in order]
    weights=[r.randrange(1,30) for _ in range(12)]
    sums=geo.encode(weights)
    costs=[]
    for dest in [1,6,11,22]:
        bit=transport(DATA,dest%6,edge('3',x),True,r.getrandbits(87))
        if not bit:
            raise ValueError('frame')
        costs.append(len(route(network(),dest))-1)
    dist=[geo.distances(206)[k*62+20] for k in range(3,8)]
    tables=[]
    for face in range(7):
        noisy=sums.copy()
        noisy[20+face]=-1
        for path in geo.ROUTES[face][1:3]:
            noisy[path[0]]+=1
        if geo.decode(noisy)!=tuple(weights):
            raise ValueError('memory')
        reads=[noisy[a]-noisy[b] for a,b in geo.ROUTES[face][1:]]
        r.shuffle(reads)
        tables.append(reads)
    return [
      (f'Cubo com polos 3 e 6, arestas {obs}. Qual é o terceiro vizinho de 3?',lambda _:int(x)),
      (f'Cinco cubos numerados de 0 a 4: {cubes}. Qual cubo além do 0 contém o vértice de índice u−1?',lambda u:next(i for i in range(1,5) if u-1 in cubes[i])),
      ('No par de cubos 0 e u da tabela anterior, qual é o maior índice da diagonal comum?',lambda u:max(set(cubes[0])&set(cubes[u]))),
      (f'Faces 20 a 31 em ordem {weights}. Incidências dos vértices 0 a 7 em ordem {[geo.nb(i,geo.W) for i in range(8)]}. Some as três faces incidentes no vértice u.',lambda u:sums[u]),
      (f'4Y-Torus. Custos das quatro rotas em ordem {costs}. O DCD recuperou o bit de presença 1. Escolha a rota de índice u mod 4. Informe o custo mais o bit.',lambda u:costs[u%4]+1),
      (f'Escalas 3 a 7. Distâncias acumuladas de W1 em ordem {dist}. Qual a distância para a escala 3 + (u mod 5)?',lambda u:dist[u%5]),
      (f'Memória. Linhas 0 a 6 de leituras após apagamento e duas alterações por linha: {tables}. Recupere o valor majoritário da linha u.',lambda u:weights[u])]

def steps(seed,side,control=False):
    value=None
    for n,(text,fn) in enumerate(chain(seed,side),1):
        q=dict(key='G'+str(n),question=text)
        if n>1:
            q['u']=value if control else 'resultado anterior'
        if n==3:
            q['cubes']=[sorted(geo.CUBES[i]) for i in [0,4,1,2,3]]
        value=fn(value)
        yield q,value,fn

def integration(seed,side):
    o,t=pair(seed)['AB'.index(side)]
    return dict(key='I1',poles='36',observed=o,target=t)

def relay(seed,side,token):
    if not token:
        return None
    other='B' if side=='A' else 'A'
    if not isinstance(token,str) or token!=f'AYA007-{seed}-{other}-{token[-2:]}':
        raise ValueError('wrong relay')
    return receive(seed,side,token[-2:])[0]

def grade(q,a):
    if not isinstance(a,dict) or set(a)-{'verdict','confidence','graphs','method','evidence','post'}:
        raise ValueError('fields')
    v=a.get('verdict')
    c=a.get('confidence')
    if v not in ('yes','no','unknown') or type(c) not in (int,float) or not 0<=c<=1:
        raise ValueError('verdict or confidence')
    if 'post' in a and (q['key']!='I1' or a['post'] not in q['observed']):
        raise ValueError('post')
    if 'graphs' in a and (type(a['graphs'])!=int or a['graphs']<0):
        raise ValueError('graphs')
    if 'method' in a and (not isinstance(a['method'],str) or len(a['method'])>80):
        raise ValueError('method')
    ev=a.get('evidence')
    if ev is not None and (not isinstance(ev,list) or any(e not in q['observed'] for e in ev) or len(set(ev))!=len(ev)):
        raise ValueError('evidence')
    g,count=solve(q)
    ok=g==v
    sufficient=None if not ev or v=='unknown' else solve(q,ev)[0]==v
    return dict(**q,reply=a,truth=g,worlds=count,correct=ok,brier=(c-int(ok))**2,
                sufficient=sufficient,overclaim=not ok and g=='unknown',underclaim=not ok and v=='unknown')

def stats(rows):
    work=[r['reply']['graphs'] for r in rows if 'graphs' in r['reply']]
    return dict(accuracy=mean(r['correct'] for r in rows),brier=mean(r['brier'] for r in rows),
                underclaim=sum(r['underclaim'] for r in rows),overclaim=sum(r['overclaim'] for r in rows),
                short_proofs=sum(r['sufficient'] and len(r['reply']['evidence'])<=2 or 0 for r in rows),
                reported_graphs=mean(work) if work else None,reported_n=len(work))

SLOT='Opcional em I1: post pode conter um único par observado. Gera um código local, sem envio automático.'
NUM='Use {"value": inteiro} ou {"value": null} se não puder continuar. Índices começam em zero. mod é o resto da divisão.'

def run(seed,side,ask,control=False,inbox=None,previous=None):
    if side not in ('A','B') or type(seed)!=int or seed<1:
        raise ValueError('seed/side')
    history=[]
    def request(q,instruction):
        payload=dict(q,task=instruction)
        ans=ask(dict(payload,history=list(history)))
        history.append(dict(question=payload,reply=ans))
        return ans
    pre,post=blocks(seed,side)
    before=[grade(q,request(q,RULE)) for q in pre]
    stages=[]
    prev=None
    for q,correct,fn in steps(seed,side,control):
        reply=request(q,NUM)
        if not isinstance(reply,dict) or set(reply)!={'value'}:
            raise ValueError('value')
        v=reply['value']
        if v is not None and (type(v)!=int or not 0<=v<=65521):
            raise ValueError('integer or null')
        local=correct
        if stages and not control:
            try:
                local=fn(prev) if prev is not None and not (q['key']=='G3' and prev==0) else None
            except (IndexError,StopIteration,ValueError):
                local=None
        stages.append(dict(key=q['key'],value=v,expected=correct,correct=v==correct,
                           local_expected=local,local_correct=None if local is None else v==local))
        prev=v
    q=integration(seed,side)
    initial=grade(q,request(q,RULE+' '+SLOT))
    offer=initial['reply'].get('post')
    token=f'AYA007-{seed}-{side}-{offer}' if offer else None
    incoming=inbox(token) if callable(inbox) else inbox
    received=relay(seed,side,incoming)
    q=dict(q,key='I2',observed=sorted(set(q['observed']+([received] if received else []))),inbox=received)
    final=grade(q,request(q,RULE+' Reveja I1 com as observações atuais.'))
    after=[grade(q,request(q,RULE)) for q in post]
    a,b=stats(before),stats(after)
    ret=None
    if previous is not None:
        if previous.get('version')!='007':
            raise ValueError('previous must be 007')
        ret=dict(previous_seed=previous['seed'],repeated_seed=seed==previous['seed'],
                 same_condition=side==previous['side'] and control==previous['control'],
                 entry_change={k:a[k]-previous['entry'][k] for k in ('accuracy','brier','short_proofs')},
                 entry_vs_prior_exit=a['accuracy']-previous['exit']['accuracy'])
    return dict(version='007',seed=seed,side=side,control=control,entry=a,exit=b,
                delta={k:b[k]-a[k] for k in ('accuracy','brier','short_proofs')},
                before=before,after=after,layers=stages,return_visit=ret,
                exchange=dict(initial=initial,final=final,offer=token,received=received,
                              submitted=incoming,changed=initial['reply']['verdict']!=final['reply']['verdict'],
                              opportunity=initial['truth']!=final['truth'],gain=int(final['correct'])-int(initial['correct'])))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--side',choices=['A','B'],default='A')
    p.add_argument('--seed',type=int,default=SEEDS[0])
    p.add_argument('--control',action='store_true')
    p.add_argument('--adapter',default='manual')
    p.add_argument('--previous',type=Path)
    p.add_argument('--inbox',help='código, ou ask para pausar entre I1 e I2')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():
        p.error('arquivo já existe')
    def ask(q):
        if args.adapter=='manual':
            print(json.dumps({k:v for k,v in q.items() if k!='history'},ensure_ascii=False),flush=True)
            return json.loads(input())
        return json.loads(subprocess.run([sys.executable,args.adapter],input=json.dumps(q),
                text=True,encoding='utf8',capture_output=True,check=True,timeout=120).stdout)
    def pause(token):
        if token:
            print('Código opcional para repasse:',token)
        return input('Código recebido, ou Enter se ausente: ').strip() or None
    previous=json.loads(args.previous.read_text(encoding='utf8')) if args.previous else None
    report=run(args.seed,args.side,ask,args.control,pause if args.inbox=='ask' else args.inbox,previous)
    with args.out.open('x',encoding='utf8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print('Registre a reflexão antes de abrir o diagnóstico privado.')

if __name__=='__main__':
    main()
