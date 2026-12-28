import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from itertools import combinations
from collections import Counter
from lens007 import *
from publicar007 import generate

def neutral(q):
    if q['key'].startswith('G'):
        return {'value':None}
    return {'verdict':'unknown','confidence':.7}

class Test007(unittest.TestCase):
    def test_blocks(self):
        seen=set()
        for s in SEEDS:
            for side in 'AB':
                for block in blocks(s,side):
                    self.assertEqual(Counter(solve(q)[0] for q in block),dict(yes=2,no=2,unknown=2))
                    for q in block:
                        self.assertEqual(len(worlds(q['poles'])),120)
                        self.assertEqual(solve(q)[1],2)
                        self.assertNotIn(q['target'],q['observed'])
                        item=q['poles'],tuple(q['observed']),q['target']
                        self.assertNotIn(item,seen)
                        seen.add(item)
                        if q['key'][0]=='S':
                            self.assertFalse(set(q['poles']) & set('36'))
                        v=solve(q)[0]
                        if v!='unknown':
                            ev=next(list(o) for o in combinations(q['observed'],2) if solve(q,o)[0]==v)
                            self.assertTrue(grade(q,dict(verdict=v,confidence=1,evidence=ev))['sufficient'])
        self.assertEqual(len(seen),48)

    def test_relay(self):
        for s in SEEDS:
            for j,side in enumerate('AB'):
                q=integration(s,side)
                self.assertEqual(solve(q)[0],'unknown')
                outcomes=set()
                for e in pair(s)[1-j][0]:
                    token=f'AYA007-{s}-{"AB"[1-j]}-{e}'
                    self.assertEqual(relay(s,side,token),e)
                    outcomes.add(solve(q,q['observed']+[e])[0])
                self.assertTrue(outcomes-{'unknown'})
                self.assertIn('unknown',outcomes)
        for bad in ['AYA007-81008-A-15','AYA007-81128-B-16','AYA007-81008-B-36','text']:
            with self.assertRaises(ValueError):
                relay(81008,'A',bad)

    def test_chain(self):
        for s in SEEDS:
            for side in 'AB':
                r=list(steps(s,side))
                c=list(steps(s,side,True))
                self.assertEqual(len(r),7)
                for i in range(1,7):
                    self.assertEqual(r[i][0]['u'],'resultado anterior')
                    self.assertEqual(c[i][0]['u'],r[i-1][1])
                    self.assertEqual(c[i][1],r[i][1])
                self.assertEqual(r[2][1],max(set(r[2][0]['cubes'][0]) & set(r[2][0]['cubes'][r[1][1]])))

    def test_context_and_return(self):
        calls=[]
        def ask(q):
            self.assertEqual(len(q['history']),len(calls))
            self.assertNotIn('truth',str(q))
            calls.append(q)
            if q['key']=='I1':
                return dict(neutral(q),post=q['observed'][0])
            return neutral(q)
        a=run(81008,'A',ask,inbox='AYA007-81008-B-78')
        self.assertEqual(len(calls),21)
        self.assertTrue(a['exchange']['opportunity'])
        self.assertEqual(a['exchange']['offer'],'AYA007-81008-A-15')
        b=run(81128,'A',neutral,previous=a)
        self.assertFalse(b['return_visit']['repeated_seed'])
        self.assertIsNone(b['exit']['reported_graphs'])
        self.assertEqual(b['entry']['underclaim'],4)
        self.assertIsNone(b['exchange']['received'])

    def test_cascade(self):
        def wrong(q):
            if q['key']=='G1': return {'value':1}
            if q['key']=='G2': return {'value':3}
            return neutral(q)
        r=run(81008,'A',wrong)
        self.assertFalse(r['layers'][1]['correct'])
        self.assertTrue(r['layers'][1]['local_correct'])

    def test_reject(self):
        q=integration(81008,'A')
        for ext in [dict(confidence=2),dict(evidence=['36']),dict(post='36'),dict(graphs=-1)]:
            with self.assertRaises(ValueError):
                grade(q,dict(neutral(q),**ext))

    def test_booklets(self):
        with TemporaryDirectory() as d:
            generate(d)
            files=list(Path(d).glob('*.md'))
            self.assertEqual(len(files),9)
            for p in files:
                self.assertEqual(p.read_text(encoding='utf8'),Path(__file__).with_name(p.name).read_text(encoding='utf8'))
