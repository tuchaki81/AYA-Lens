from pathlib import Path
import json
import unittest
from tempfile import TemporaryDirectory

from lens012 import (BASE, WORLD, PAIRS, DEMO, compatible, open_pairs, paths, visit,
                     cycle, contributions, benchmark, torus, network, TICKS, evaluate)


class Lens012(unittest.TestCase):
    def test_parity(self):
        for g in WORLD:
            for e, routes in paths(g).items():
                self.assertNotIn(e,g)
                for path in routes:
                    self.assertEqual(len(set(path)),4)
            for a,b in g:
                for c,d in g:
                    ends = set(a+b)^set(c+d)
                    if len(ends)==2:
                        self.assertNotIn(''.join(sorted(ends)),g)
        self.assertEqual(paths(BASE),{'57':['5137']})

    def test_residual(self):
        a = visit(ideas=DEMO,target='57')
        b = cycle(a,{},absent=['25'],target='57')
        c = cycle(b,{},absent=['45'],target='57',depth=1)
        self.assertEqual([r['worlds'] for r in (a,b,c)],[6,5,4])
        self.assertNotIn('25',a['lineage']['57']['refuted_parents'])
        self.assertIn('25',b['lineage']['57']['refuted_parents'])
        self.assertIn('57',b['reactivated'])
        self.assertIn(['25','27'],c['lineage']['57']['parents'])
        self.assertEqual(c['changes']['57'],['unknown','yes'])
        self.assertNotIn('57',c['open_geometry'])

    def test_routes(self):
        adj = network()
        for e in PAIRS:
            p = torus(e)
            self.assertEqual(p[0],0)
            self.assertTrue(all(b in adj[a] for a,b in zip(p,p[1:])))
            self.assertEqual(TICKS[e],2*(len(p)-1))

    def test_global(self):
        r = visit()
        q,t = r['global'].values()
        self.assertEqual([q['query'],t['query']],['18','34'])
        for node in (q,t):
            costs = [evaluate(node,g) for g in WORLD if BASE <= g]
            self.assertEqual(sum(x for x,y in costs),16)
            self.assertEqual(sum(y for x,y in costs),6*node['mean_ticks'])
        self.assertEqual([q['mean_ticks'],t['mean_ticks']],[24,11])
        self.assertEqual(r['ticks_at_min_queries'][0],11)
        single = visit(observed=['48','78'])
        self.assertEqual(single['global']['ticks']['expected_cost'],0)

    def test_consensus(self):
        def feed(url):
            return dict(version=1,entries=[dict(id=i,body='AYA011 oficina009 '+s)
                                          for i,s in enumerate(['+25','+25','-25'],1)],next=None)
        src,rec = contributions(feed)
        a = visit(sources=src,records=rec)
        self.assertEqual(a['worlds'],6)
        self.assertFalse(a['claims_audit']['25']['contradicted'])
        b = cycle(a,{},absent=['25'])
        self.assertTrue(b['claims_audit']['25']['contradicted'])
        self.assertIn('25',b['disagreements'])

    def test_async(self):
        with TemporaryDirectory() as d:
            db = Path(d)/'a.db'
            visit(db,ideas=['12'])
            with self.assertRaises(ValueError):
                visit(db,absent=['13'])
            b = visit(db,ideas=['18'])
            self.assertEqual(b['visit'],2)
            self.assertIn('28',b['joint_only'])
            self.assertEqual(b['origins']['12'],['visit-1'])

    def test_benchmark(self):
        r = benchmark()
        self.assertEqual(r,json.loads(Path(__file__).with_name('resultados012.json').read_text()))
        self.assertEqual([sum(row[k] for row in r['residual']) for k in
                          ('events','yes','no','unknown')],[23724,3336,3360,17028])
        for row in r['residual']:
            self.assertEqual(row['events'],sum(row[k] for k in ('yes','no','unknown')))
        self.assertEqual(len(open_pairs(compatible(BASE))),15)

    def test_example(self):
        self.assertEqual(visit(ideas=DEMO,target='57'),
                         json.loads(Path(__file__).with_name('exemplo012.json').read_text()))
