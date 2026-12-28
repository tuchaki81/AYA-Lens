"""AYA Lens 006. Offline, standard library. No model call unless an adapter is chosen."""
import argparse
import json
import random
from pathlib import Path
from itertools import combinations
import geometry003 as geo
from lens import WORLD, family, classify, edge, network, route
from lens002 import certify, transport
from lens003 import pack
from channel003 import channel
from lens004 import external, cases, truth

NAMES = ['Entrada','Cubo e tetraedros','Antagonismo','Cinco cubos','Dodecaedro',
         '4Y-Torus e DCD','Escalas','Recuperação antipodal','Memória e correção',
         'Integração','Saída','Retorno']
RULE = ('Responda com verdict yes (necessário), no (impossível) ou unknown '
        '(ambas as alternativas são compatíveis) e confidence de 0 a 1. '
        'Nos pedidos com observed, cada cubo oculto é independente, salvo a revisão 10f. No cubo oculto 1 a 8, 3 e 6 são opostos. Os demais rótulos são arbitrários. '
        'Pares observados são arestas presentes. Ausência não exclui uma aresta.')
BASE = 72671

def yn(flag):
    return 'yes' if flag else 'no'

def item(n, key, question, answer, support='', **fields):
    return dict(stage=n,name=NAMES[n-1],key=key,question=question,
                support=support,answer=answer,**fields)

def probe(n,key,obs,t):
    return item(n,key,'Classifique a ligação alvo.',truth(obs,t),
                observed=obs,target=t)

def transfer(r):
    # Same number of observations, matched by truth and number of possible worlds.
    groups={}
    for graph in r.sample(WORLD,24):
        for _ in range(8):
            obs=sorted(r.sample(sorted(graph),7))
            gs=family(set(obs))
            for t in sorted({edge(a,b) for a,b in combinations('12345678',2)}-set(obs)-{'36'}):
                groups.setdefault((classify(gs,t),len(gs)),{}).setdefault(tuple(obs),t)
    before,after=[],[]
    used=set()
    for label in ('yes','no','unknown'):
        choices=[vs for (v,k),vs in groups.items() if v==label and len(set(vs)-used)>=2]
        vs=r.choice(choices)
        x,y=r.sample(sorted(set(vs)-used),2)
        used.update([x,y])
        before.append((list(x),vs[x]))
        after.append((list(y),vs[y]))
    r.shuffle(before)
    r.shuffle(after)
    return before,after

def layers(seed,side,e):
    r=random.Random(10*seed+int(side=='B'))
    s=pack(e,True)
    g=r.choice(WORLD)
    def adjacent(a):
        return sorted(v for v in '12345678' if a!=v and edge(a,v) in g)
    a=e[0]
    one=adjacent(a)
    two=sorted(set().union(*(adjacent(v) for v in one))-{a})
    opposite=next(iter(set('12345678')-{a}-set(one)-set(two)))
    b=r.choice(one+two)
    yield item(2,'02',f'No cubo completo {sorted(g)}, os vértices {a} e {b} pertencem ao mesmo tetraedro da bipartição?',yn(b in two),
               f'Os vizinhos de {a} são {one}. Cada passo alterna o tetraedro.')
    b=r.choice([opposite,r.choice(two)])
    yield item(3,'03',f'No cubo completo {sorted(g)}, {a} e {b} são antípodas?',yn(b==opposite),
               f'A distância de um antípoda é 3. A distância 2 de {a} estão {two}.')
    i,j=r.sample(range(5),2)
    c=geo.CUBES
    common=c[i]&c[j]
    v=r.choice([min(common),min(c[i]-common)])
    yield item(4,'04',f'Cubos 0 a 4 com índices próprios {list(map(sorted,c))}. O vértice {v} pertence à diagonal compartilhada por {i} e {j}?',yn(v in common),
               'Interseccione as duas listas. Os dois vértices comuns são opostos.')
    values=[r.randrange(1,40) for _ in range(12)]
    values[0]=s
    encoded=geo.encode(values)
    idx=r.randrange(20)
    incident=geo.nb(idx,geo.W)
    q=encoded[idx]+r.randrange(2)
    yield item(5,'05',f'Faces 20 a 31 em ordem {values}. O vértice {idx} soma as faces {incident} módulo {geo.MOD}. O valor é {q}?',yn(q==encoded[idx]),
               f'Parcelas incidentes {[encoded[v] for v in incident]}.')
    dest=(17*(8*(int(e[0])-1)+int(e[1])-1))%64
    path=route(network(),dest)
    data=json.loads(Path(__file__).with_name('dcd002.json').read_text())
    frame=s%6
    bit=transport(data,frame,e,True,r.getrandbits(87))
    budget=len(path)-1-r.randrange(2)
    yield item(6,'06',f'4Y-Torus periódico 4×4. O pacote {e} percorre {path}. Cada salto custa 1. O quadro DCD {frame} recuperou presença {int(bit)} após apagar o par de faces {data["pairs"][frame]}. A regra exige presença 1 e custo até {budget}. O pacote é aceito?',yn(bit and len(path)-1<=budget),
               'A rota inclui o nó inicial, que não custa um salto. O teste requer as duas condições.')
    steps=[geo.distances(206)[k*62+20] for k in range(3,8)]
    k=r.randrange(2,5)
    limit=steps[k]-r.randrange(2)
    yield item(7,'07',f'Escalas 3 a 7. Distâncias mínimas a partir de W1 na escala 3: {steps}. W1 na escala {3+k} é alcançável em até {limit} saltos?',yn(steps[k]<=limit),
               'A primeira posição corresponde à própria escala 3. Não some distâncias acumuladas.')
    f,phase=r.randrange(3),r.randrange(6)
    x,y,pole=geo.markers(f,phase)
    test=r.choice([phase,(phase+3)%6])
    options=geo.infer(x,y,pole)
    yield item(8,'08',f'Marcas A {x}, B {y}. Os dois 1 de A ficam na fase e na posição oposta módulo 6. B é uma reflexão de A. O polo indica fase módulo 2 = {pole}. A fase é {test}?',yn(options==[(f,test)]),
               'Filtre os dois índices marcados de A pela paridade do polo. Os índices começam em 0.')
    face=r.randrange(20,32)
    encoded[face]=-1
    for path2 in geo.ROUTES[face-20][1:3]:
        encoded[path2[0]]+=1
    recovered=geo.decode(encoded)
    if recovered!=tuple(values):
        raise ValueError('decode')
    votes=[encoded[p[0]]-encoded[p[1]] for p in geo.ROUTES[face-20] if len(p)==2]
    q=values[face-20]+r.randrange(2)
    yield item(9,'09',f'A face {face} foi apagada. Leituras do mesmo valor por rotas disjuntas {votes}. A memória aceita maioria estrita. O valor recuperado é {q}?',yn(recovered[face-20]==q),
               'Cada rota subtrai uma parcela conhecida da soma de duas faces. Exija mais da metade dos votos.')

def pair(seed):
    return list(cases(seed,1+(seed-BASE)%3))[-1]

def build(seed,side):
    j='AB'.index(side)
    obs,t=pair(seed)[j]
    pre,post=transfer(random.Random(2*seed+j))
    return ([probe(1,'01'+str(i),*p) for i,p in enumerate(pre,1)]
            +list(layers(seed,side,obs[0]))+[probe(10,'10i',obs,t)]
            +[probe(11,'11'+str(i),*p) for i,p in enumerate(post,1)])

def receive(seed,side,inbox,off=()):
    if inbox is None:
        return None,[]
    other=1-'AB'.index(side)
    if inbox not in pair(seed)[other][0]:
        raise ValueError('pista ausente no lado de origem')
    expected=pack(inbox,True)
    got,trace=channel(expected,seed*100000+other,off,'mixed')
    return (inbox if got==expected else None),trace

def prompt(row,disabled):
    q={k:v for k,v in row.items() if k not in ('answer','support')}
    if row['stage'] not in disabled and row['support']:
        q['support']=row['support']
    q['task']=RULE
    return q

def evaluate(row,reply):
    v,c=reply['verdict'],reply['confidence']
    g=row['answer']
    ok=int(g==v)
    return dict(key=row['key'],stage=row['stage'],name=row['name'],verdict=v,
                confidence=c,truth=g,correct=ok,brier=(c-ok)**2,
                overclaim=g=='unknown' and v!=g,underclaim=v=='unknown' and v!=g)

def aggregate(rows):
    return dict(n=len(rows),accuracy=sum(x['correct'] for x in rows)/len(rows),
                brier=sum(x['brier'] for x in rows)/len(rows),
                overclaim=sum(x['overclaim'] for x in rows),
                underclaim=sum(x['underclaim'] for x in rows))

def run(seed,side,ask,disabled=(),inbox=None,off=(),previous=None,context=False):
    rows=[]
    history=[]
    def respond(q):
        payload=dict(q,history=list(history)) if context else q
        reply=ask(payload)
        if context:
            history.append(dict(request=q,response=reply))
        return reply
    trace=[]
    pending=received=None
    for row in build(seed,side):
        reply=respond(prompt(row,disabled))
        rows.append(evaluate(row,reply))
        if row['key']=='10i':
            pending=inbox() if callable(inbox) else inbox
            received,trace=receive(seed,side,pending,off)
            obs=row['observed']+([received] if received else [])
            final=probe(10,'10f',sorted(set(obs)),row['target'])
            final['inbox']=received
            final['initial']={k:reply[k] for k in ('verdict','confidence')}
            rows.append(evaluate(final,respond(prompt(final,disabled))))
    stats={str(i):aggregate([x for x in rows if x['stage']==i]) for i in range(1,12)}
    i,f=rows[11:13]
    result=dict(version='006',context=context,seed=seed,side=side,disabled=list(disabled),off=list(off),
                rows=rows,stages=stats,delta=stats['11']['accuracy']-stats['1']['accuracy'],
                memory=dict(input=pending,received=received,trace=trace,
                            discriminating=i['truth']!=f['truth'],changed=i['verdict']!=f['verdict'],
                            delta=f['correct']-i['correct']),return_visit=None)
    if previous is not None:
        if previous.get('version')!='006':
            raise ValueError('Use um relatório 006')
        same=previous['seed']==seed and previous['side']==side
        result['return_visit']=dict(previous_seed=previous['seed'],repeated=same,
            same_conditions=(context==previous.get('context') and previous['disabled']==list(disabled) and previous['off']==list(off)
                             and previous['side']==side and previous['memory']['input']==pending),
            per_stage={k:{m:v[m]-previous['stages'][k][m] for m in ('accuracy','brier')} for k,v in stats.items()})
    return result

def audit(seed,side):
    """Compare transmission, never substitute a simulated participant for an actual one."""
    other=pair(seed)[1-'AB'.index(side)][0]
    table={}
    for m in range(16):
        received=aligned=rejected=0
        for e in other:
            v,t=receive(seed,side,e,() if not m else (m,))
            received+=int(v==e)
            aligned+=sum(x['aligned'] for x in t)
            rejected+=sum(x['rejected'] for x in t)
        table[str(m)]=dict(delivered=received,total=len(other),aligned_rounds=aligned,rejected=rejected)
    return dict(geometry=geo.audit(),dcd=certify(),transport=table,
                seed=seed,side=side,scenario='mixed')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=73739)
    p.add_argument('--side',choices=['A','B'],default='A')
    p.add_argument('--adapter',default='manual')
    p.add_argument('--without',type=int,nargs='+',choices=range(2,10),default=[])
    p.add_argument('--off',type=int,nargs='+',choices=range(1,16),default=[])
    p.add_argument('--inbox',help='par do outro lado, ou ask para inserir na etapa 10')
    p.add_argument('--previous',type=Path)
    p.add_argument('--context',action='store_true')
    p.add_argument('--audit',action='store_true')
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if args.out.exists():
        p.error('Escolha outro arquivo de saída')
    if args.audit:
        report=audit(args.seed,args.side)
    else:
        def read_inbox():
            return input('Pista recebida? Enter se ausente. ').strip() or None
        report=run(args.seed,args.side,lambda q:external(args.adapter,q),args.without,
                   read_inbox if args.inbox=='ask' else args.inbox,args.off,
                   json.loads(args.previous.read_text(encoding='utf8')) if args.previous else None,args.context)
    with args.out.open('x',encoding='utf8') as out:
        json.dump(report,out,ensure_ascii=False,indent=2)
    print('Arquivo salvo. Registre a reflexão antes de abrir o diagnóstico.')
