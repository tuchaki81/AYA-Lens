import json
import unittest
from itertools import permutations
from pathlib import Path

import lens019 as m
from lens import network


def check_cost(target,pool):
    # Independent search. Optimize solved, queries and hops together without choose().
    graph = network()
    costs = {0:0}
    todo = [0]
    for u in todo:
        for v in graph[u]:
            if v not in costs:
                costs[v] = costs[u]+1
                todo.append(v)

    def best(gs,remaining):
        if len({target in g for g in gs})==1:
            return len(gs),0,0
        score = (0,0,0)
        if remaining:
            for e in pool-{target}:
                left = [g for g in gs if e in g]
                right = [g for g in gs if e not in g]
                if not left or not right:
                    continue
                a,b = best(left,remaining-1),best(right,remaining-1)
                dest = (17*((int(e[0])-1)*8+int(e[1])-1))%64
                score = max(score,(a[0]+b[0],a[1]+b[1]-len(gs),
                                   a[2]+b[2]-2*costs[dest]*len(gs)))
        return score
    return best(m.WORLDS,2)


class Dissonance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = m.benchmark()

    def test_reproduction(self):
        self.assertEqual(json.loads(Path(__file__).with_name('results019.json').read_text()),self.r)

    def test_witnesses(self):
        a = m.inspect(m.BASE,[],['12','23'],'25')
        self.assertFalse(a['verified_cycle'])
        self.assertEqual(a['joint_hypothetical_worlds'],0)
        self.assertEqual(a['verified_worlds'],6)
        self.assertEqual(a['verdict'],'unknown')
        self.assertEqual({x['pair'] for x in a['prior_cycle']},{'12','13','23'})
        self.assertEqual({x['pair'] for x in a['new_joint_cycle_if_present']},{'12','15','25'})
        self.assertFalse(m.odds({'12','13','23'},'45'))
        self.assertFalse(m.odds({'12','13','23'},'12'))
        self.assertEqual(len(m.odds({'12','23','34','45'},'15')),5)
        self.assertFalse(m.odds({'12','23','34'},'14'))

    def test_evidence(self):
        a = m.inspect(['36'],[],[],'12')
        self.assertEqual(a['status'],'conflict')
        self.assertFalse(a['verified_cycle'])
        self.assertEqual(a['core'],[dict(pair='36',present=True)])
        self.assertEqual(m.inspect(['12','23'],[],[],'13')['verdict'],'no')
        self.assertEqual(m.inspect([],['12'],['12'],'12')['refuted_ideas'],['12'])
        self.assertEqual(m.inspect(['12','23','13'],[],[],'45')['status'],'conflict')

    def test_history(self):
        a,b,c,d = self.r['example']
        self.assertTrue(b['lineage']['25']['still_open'])
        self.assertIn('12',b['lineage']['25']['refuted'])
        self.assertIsNone(c['audit']['verdict'])
        self.assertEqual(d['visit'],3)
        self.assertEqual(d['audit']['absent'],['12'])
        self.assertEqual(self.r['naive_veto']['12,23']['solved'],0)

    def test_permutations(self):
        for s in self.r['conditions'].values():
            v = s['coverage_by_mask']
            self.assertEqual(len(v),64)
            totals = [0]*6
            for perm in permutations(range(6)):
                mask = 0
                for j in perm:
                    enlarged = mask | (1<<j)
                    totals[j] += v[enlarged]-v[mask]
                    mask = enlarged
            for i,k in enumerate(m.GATES):
                self.assertAlmostEqual(totals[i]/720,s['channels'][k]['shapley'],places=5)
            self.assertEqual(len(s['interactions']),15)
        self.assertAlmostEqual(self.r['shapley_contrasts']['recall']['interaction'],16.666667)

    def test_transport(self):
        for s in self.r['conditions'].values():
            pool = set().union(*s['pools'].values())
            exact = [check_cost(t,pool) for t in m.TARGETS]
            self.assertEqual(tuple(map(sum,zip(*exact))),(88,-126,-648))
            for p in s['policies'].values():
                self.assertEqual((p['solved'],p['queries']),(88,126))
                self.assertTrue(all(a!=b for a,b in zip(m.TARGETS,p['first'])))
            self.assertEqual(s['policies']['transport']['ticks'],648)
            self.assertEqual(s['policies']['lexical']['ticks'],1410)
