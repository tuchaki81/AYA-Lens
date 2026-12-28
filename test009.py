import unittest
from itertools import combinations, permutations
import json
from pathlib import Path
from lens import CUBE
from lens009 import analyze, catalog, render, workshop

BASE=['13','15','24','37']
ROOT=Path(__file__).parent

class OpenWorkshop(unittest.TestCase):
    def test_order_and_complementarity(self):
        for p in permutations(['26','57','78']):
            self.assertEqual(analyze(BASE,'12',list(p[:2]))['verdict'],'unknown')
            self.assertEqual(analyze(BASE,'12',list(p))['solutions'],[sorted(CUBE)])
        self.assertEqual([t['worlds'] for t in catalog()['complementaridade']['trace']],[6,3,2,1])

    def test_minimum(self):
        options=sorted(CUBE-set(BASE)-{'12'})
        self.assertEqual([c for n in (1,2) for c in combinations(options,n)
                          if analyze(BASE,'12',list(c))['verdict']=='yes'],[('48','78')])

    def test_duplicate_conflict(self):
        c=catalog()
        self.assertEqual(c['repeticao']['trace'][-1]['removed'],0)
        self.assertEqual(c['incompatibilidade']['verdict'],'conflict')
        self.assertEqual(c['incompatibilidade']['solutions'],[])
        self.assertEqual(analyze(BASE,'12',[])['verdict'],'unknown')

    def test_invalid(self):
        for e in ('11','12','81','09',None):
            with self.assertRaises(ValueError):
                analyze(BASE,'12',[e])
        with self.assertRaises(ValueError):
            analyze(['36'],'12',[])

    def test_public_walk(self):
        result=workshop()
        self.assertEqual([r['solution'] for r in result['walk']],[1,3,7,47,7,3,9])
        self.assertTrue(result['channel']['faithful'])
        self.assertEqual(result['geometry']['points'],62)
        self.assertEqual(result['hidden_pole_worlds'],840)
        self.assertEqual(render(),(ROOT/'TRAVESSIA-009.md').read_text(encoding='utf8'))
        info=json.loads((ROOT/'aya009.json').read_text(encoding='utf8'))
        for p in info.values():
            if isinstance(p,str) and p.endswith(('.json','.md','.py')):
                self.assertTrue((ROOT/p).is_file())
