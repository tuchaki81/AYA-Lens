"""AYA Lens 005. Offline only. Two decisions per visit."""
import argparse
import json
import sqlite3
from pathlib import Path
from lens004 import external, payload, truth, cases, deliver

def visit(seed,side,adapter,board=None,publish=False):
    j='AB'.index(side)
    pair=list(cases(seed,1+(seed-72671)%3))[-1]
    obs,t=pair[j]
    other=pair[1-j][0]
    def ask(final,inbox):
        q=payload('D' if publish else 'A',obs,t,[],final,inbox)
        q.update(id=seed,side=side)
        return external(adapter,q)
    a=ask(False,None)
    inbox=None
    if board:
        db=sqlite3.connect(board)
        try:
            with db:
                db.execute('CREATE TABLE IF NOT EXISTS traces (id INTEGER, side INTEGER, edge TEXT, PRIMARY KEY(id,side,edge))')
                e=a.get('post')
                if e and publish:
                    if deliver('D',e,seed*100000+j,'mixed',())!=(e,'faithful'):
                        raise ValueError('channel failed')
                    db.execute('INSERT OR IGNORE INTO traces VALUES(?,?,?)',(seed,j,e))
                choices=[e for e, in db.execute('SELECT edge FROM traces WHERE id=? AND side=? ORDER BY edge',(seed,1-j)) if e in other]
                inbox=next((e for e in choices if e not in obs),choices[0] if choices else None)
        finally:
            db.close()
    b=ask(True,inbox)
    def score(r,extra):
        g=truth(obs+([extra] if extra else []),t)
        v=r['verdict']
        return dict(**r,truth=g,correct=v==g,brier=(r['confidence']-int(g==v))**2,
                    overclaim=g=='unknown' and v!=g,underclaim=v=='unknown' and v!=g)
    first,last=score(a,None),score(b,inbox)
    return dict(id=seed,side=side,observed=obs,target=t,inbox=inbox,initial=first,final=last,
                changed=a['verdict']!=b['verdict'],discriminating=first['truth']!=last['truth'],
                delta=int(last['correct'])-int(first['correct']))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--adapter',default='manual')
    p.add_argument('--seed',type=int,default=72671)
    p.add_argument('--side',choices=['A','B'],default='A')
    p.add_argument('--board')
    p.add_argument('--publish',action='store_true')
    p.add_argument('--rounds',type=int,default=1)
    p.add_argument('--out',default='private-005.json')
    a=p.parse_args()
    if a.publish and not a.board: p.error('choose a shared local --board')
    if a.rounds<1 or Path(a.out).exists(): p.error('use positive rounds and a fresh output path')
    results=[visit(a.seed+i,a.side,a.adapter,a.board,a.publish) for i in range(a.rounds)]
    with open(a.out,'x',encoding='utf8') as f: json.dump(results,f,indent=2)
    print('Registre sua reflexão antes de abrir',a.out)
