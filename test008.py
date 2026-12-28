import tempfile
import unittest
from lens008 import *
from collections import Counter

def replies(qs):
    return {q['key']:({'value':None} if q['key'][0]=='G' else {'verdict':'unknown','confidence':0.7}) for q in qs}

class Lens008(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(len(set(ALL)),840)
        for seed in range(6):
            views=make(seed,set())
            for side,x in views.items():
                for b in ['E','S']:
                    self.assertEqual(Counter(solve(q)[0] for q in x[b]),dict(yes=2,no=2,unknown=2))
                    for q in x[b]:
                        self.assertEqual(solve(q)[1],2)
                        self.assertEqual(benchmark(q)['verdict'],solve(q)[0])
                self.assertEqual(set(map(hidden_answer,x['H'])),set(LABELS))
                self.assertTrue(all('poles' not in q for q in x['H']))
                other=views['B' if side=='A' else 'A']
                self.assertEqual(solve(x['I'])[0],'unknown')
                self.assertTrue(any(solve(x['I'],x['I']['observed']+[e])[0]!='unknown' for e in other['I']['observed']))

    def test_blind(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'visit'
            m=new(f)
            views=m['views']
            with self.assertRaises(FileNotFoundError):
                advance(f)
            for s in SIDES:
                body=next(f.glob(f'*-{s}-1.md')).read_text(encoding='utf8')
                for k in ('"truth"',str(m['seed']),'"S1"', '"I2"', '"answer"', '"inbox"'):
                    self.assertNotIn(k,body)
                x=views[s]
                r=replies(first(x))
                if s=='B':
                    q=views['A']['I']
                    r['I1']['post']=next(e for e in x['I']['observed'] if solve(q,q['observed']+[e])[0]!='unknown')
                    r['I1']['method']='PRIVATE METHOD'
                path=f/(s+'.json')
                dump(path,r)
                lock(f,s,path,1)
                with self.assertRaises(FileExistsError):
                    lock(f,s,path,1)
            advance(f)
            with self.assertRaises(FileExistsError):
                advance(f)
            self.assertNotIn('PRIVATE METHOD',next(f.glob('*-A-2.md')).read_text(encoding='utf8'))
            self.assertIsNone(load(f/'review-B.json')['inbox'])
            with self.assertRaises(FileNotFoundError):
                finish(f,'A')
            path=f/'review.json'
            dump(path,replies([load(f/'review-A.json')]+views['A']['S']))
            lock(f,'A',path,2)
            result=finish(f,'A')
            self.assertTrue(result['integration']['opportunity'])
            self.assertFalse((f/'private-B.json').exists())
            self.assertNotIn(str(m['seed']),line(result))
            other=Path(d)/'next'
            more=new(other,prior=f)
            self.assertEqual(len(more['used']),len(m['used'])*2)
            self.assertNotEqual(more['tag'],m['tag'])
            dump(other/'a1.json',replies(first(more['views']['A'])))
            lock(other,'A',other/'a1.json',1)
            advance(other,'A')
            dump(other/'a2.json',replies([load(other/'review-A.json')]+more['views']['A']['S']))
            lock(other,'A',other/'a2.json',2)
            self.assertEqual(finish(other,'A',f)['return']['accuracy'],0)

    def test_invalid(self):
        x=make(1,set())['A']
        for key,val in [('post','36x'),('confidence',True),('examined',-1),('evidence',['99']),('graphs',2)]:
            with self.assertRaises(ValueError):
                validate(x['I'],dict(replies([x['I']])['I1'],**{key:val}))
        with self.assertRaises(ValueError):
            check(first(x),{})

    def test_proof(self):
        x=make(123,set())['A']
        q=next(q for q in x['E'] if solve(q)[0]=='yes')
        proof=next(list(p) for p in combinations(q['observed'],2) if solve(q,p)[0]=='yes')
        r=score(q,dict(verdict='yes',confidence=1,evidence=proof))
        self.assertTrue(r['proof'])
        self.assertEqual(r['brier'],0)
