"""Open AYA Lens workshop. Read-only by default. No account or network needed."""
import argparse
import json

from pathlib import Path

import geometry003 as geometry
from channel003 import channel
from lens import PAIRS, family, classify
from lens002 import certify
from lens003 import pack, unpack
from lens007 import steps
from lens008 import ALL
from metrics002 import affinity, distance

CATALOG = Path(__file__).with_name('oficina009.json')


def analyze(observed, target, contributions):
    """Combine any number of positive observations of the SAME cube."""
    if not isinstance(observed, list) or not isinstance(contributions, list):
        raise ValueError('Use listas de pares')
    if any(type(e) is not str or e not in PAIRS for e in [target]+observed+contributions):
        raise ValueError('Cada par usa dois dígitos distintos e crescentes de 1 a 8')
    if target in observed+contributions:
        raise ValueError('Não inclua o próprio alvo como evidência')
    facts=set(observed)
    trace=[]
    def snapshot(e,duplicate,prior):
        compatible=family(facts)
        state=classify(compatible,target) if compatible else 'conflict'
        trace.append(dict(edge=e,duplicate=duplicate,worlds=len(compatible),
                          removed=prior-len(compatible),verdict=state))
        return compatible
    result=snapshot(None,False,120)
    if not result:
        raise ValueError('Base incompatível com um cubo de polos 3 e 6')
    for e in contributions:
        duplicate=e in facts
        facts.add(e)
        result=snapshot(e,duplicate,len(result))
    # All completions, including counterexamples, remain visible.
    return dict(target=target,observed=sorted(facts),trace=trace,
                verdict=trace[-1]['verdict'],solutions=[sorted(g) for g in result])


def workshop(seed=9009,off=()):
    # Reuse a single deterministic stream of 007 without assigning roles.
    walk=[]
    for q,value,fn in steps(seed,None):
        walk.append(dict(**q,solution=value))
    symbol=pack('26',True)
    received,trace=channel(symbol,seed,tuple(off),'mixed')
    return dict(seed=seed,geometry=geometry.audit(),hidden_pole_worlds=len(ALL),
                dcd=certify(),walk=walk,channel=dict(sent=unpack(symbol),
                received=unpack(received),faithful=received==symbol,off=list(off),rounds=trace),
                example_affinity=affinity(distance([1,0],[1,1]),12))


def catalog(path=CATALOG):
    data=json.loads(Path(path).read_text(encoding='utf8'))
    if not isinstance(data,list) or not data:
        raise ValueError('Catálogo vazio')
    out={}
    for item in data:
        k=item['id']
        if not isinstance(k,str) or not k or k in out:
            raise ValueError('Identificador ausente ou repetido')
        r=analyze(item['observed'],item['target'],item['contributions'])
        if r['verdict']!=item['expected']:
            raise ValueError('Divergência no exemplo '+k+' • calculado '+r['verdict'])
        out[k]=r
    return out


def render(seed=9009):
    w=workshop(seed)
    page=['# Travessia aberta 009 · semente '+str(seed),
          'Todos podem consultar as soluções, experimentar outras regras e apontar erros. '
          'Os índices começam em zero. Em cada passo depois do primeiro, u recebe a resposta anterior. '
          'O operador mod indica o resto da divisão.']
    for q in w['walk']:
        page.extend(['## '+q['key'],q['question'],'**Resultado** · '+str(q['solution'])])
    page+=['## Canal geométrico',
           'A observação 26 percorre seis ciclos do cenário mixed. '
           'Esta é uma transmissão sintética. A coluna de estado compara a leitura à referência.',
           'Ciclo | Espelho | Fase | Fontes | Estado\n---|---|---|---|---\n'+'\n'.join(
               ' | '.join(str(r[k]) for k in ('round','mirror','phase','sources','state'))
               for r in w['channel']['rounds']),
           'Entrega fiel · '+('sim' if w['channel']['faithful'] else 'não'),
           '## Laboratório de evidências',
           'Polos opostos 3 e 6. Cada par observado existe. Ausência na lista deixa a questão aberta. '
           'yes indica ligação obrigatória, no indica impossibilidade, unknown admite ambas, '
           'conflict indica que nenhum cubo atende ao conjunto.']
    for k,r in catalog().items():
        page.extend(['### '+k+' · alvo '+r['target'],
                     'Passo | Cubos compatíveis | Veredito\n---|---|---\n'+'\n'.join(
                         f"{t['edge'] or 'Base'} | {t['worlds']} | {t['verdict']}" for t in r['trace'])])
    page+=['[Dados da base e das contribuições](oficina009.json) · [Código](lens009.py) · [Contribuir](CONTRIBUTING.md)']
    return '\n\n'.join(page)+'\n'


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=9009)
    p.add_argument('--off',type=int,nargs='+',choices=range(1,16),default=[])
    p.add_argument('--markdown',action='store_true')
    p.add_argument('--catalog',type=Path)
    p.add_argument('--observed',nargs='*',default=['13','15','24','37'])
    p.add_argument('--target',default='12')
    p.add_argument('--add',nargs='*')
    a=p.parse_args()
    if a.markdown:
        print(render(a.seed),end='')
    else:
        if a.add is not None:
            out=analyze(a.observed,a.target,a.add)
        elif a.catalog:
            out=catalog(a.catalog)
        else:
            out=dict(examples=catalog(),workshop=workshop(a.seed,a.off))
        print(json.dumps(out,ensure_ascii=False,indent=2))
