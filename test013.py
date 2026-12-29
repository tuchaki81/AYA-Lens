from pathlib import Path
import json
from tempfile import TemporaryDirectory
import unittest
from math import dist
from lens013 import (BASE, DEMO, BRIDGES, RINGS, visit, benchmark, carry,
                     run, contributions, plan, compatible)
from nucleo013 import L, X, W, J, G, step, sign, receivers, metric, build, dijkstra


class Nucleus(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(len(BRIDGES),15)
        for axis,ring in RINGS.items():
            self.assertEqual(sum(axis in (k[:2],k[2:]) for k in BRIDGES),3)
            for i,j in enumerate(ring[::2]):
                w,v = ring[2*i-1],ring[2*i+1]
                self.assertIn(j,J)
                self.assertIn(w,W)
                self.assertNotIn(w,G[j])
                self.assertAlmostEqual(dist(X[j],X[ring[(2*i+2)%12]]),2*L)
                self.assertEqual(sign(axis,w),-sign(axis,v))
                for phase in (-1,1):
                    self.assertEqual(sign(axis,step(axis,j,3,phase)),phase)

    def test_minimax(self):
        self.assertEqual(receivers('ABCD',3),[37,50])
        self.assertAlmostEqual(metric(2,3)[223]/L**3,2.246036773904216)
        other = dijkstra(3*62+2,build(22))
        self.assertAlmostEqual(other[223],metric(2,3)[223])

    def test_benchmark(self):
        b = benchmark()
        self.assertEqual(b,json.loads(Path(__file__).with_name('resultados013.json').read_text()))
        self.assertEqual(b['geometry']['minimax'],135)
        self.assertEqual(b['geometry']['routes'],43200)
        self.assertEqual(b['geometry']['J6'][-1],dict(advance=9,ring=18,full=14))
        self.assertEqual((b['single_erasures_ok'],b['double_erasures_ok']),(30,430))
        self.assertEqual([b['readout'][x]['identified'] for x in ('012','013')],[6,6])

    def test_locality(self):
        r = carry(BASE|DEMO,2)
        self.assertEqual(r['parents']['57']['scale'],3)
        self.assertNotIn('57',carry(BASE|DEMO,1)['parents'])
        self.assertEqual([x['phase'] for x in r['rounds']],[1,-1])
        self.assertEqual(len(carry(BASE,7)['rounds']),7)

    def test_erasures(self):
        self.assertNotIn('12',visit(ideas=DEMO,erase=[6])['nucleus']['lost_seeds'])
        self.assertIn('12',visit(ideas=DEMO,erase=[6,19])['nucleus']['lost_seeds'])
        self.assertFalse(plan(compatible(BASE),2,range(1,31))['resolved'])
        self.assertEqual(visit(ideas=DEMO,erase=[6,19])['worlds'],6)

    def test_visits(self):
        with TemporaryDirectory() as d:
            db = Path(d)/'v.db'
            visit(db,ideas=DEMO,target='57')
            with self.assertRaises(ValueError):
                visit(db,observed=['36'])
            b = visit(db,absent=['25'],target='57')
            self.assertEqual(b['visit'],2)
            self.assertIn('57',b['nucleus']['recall'])
            c = visit(db,absent=['45'],target='57')
            self.assertEqual(c['nucleus']['verdicts']['57'],'yes')

    def test_feed(self):
        sources,records = contributions(lambda url: dict(version=1,entries=[
            dict(id=1,body='AYA011 oficina009 +36')],next=None))
        a = run({},sources,records=records)
        self.assertTrue(a['claims_audit']['36']['contradicted'])
        self.assertEqual(a['worlds'],6)

    def test_example(self):
        self.assertEqual(visit(ideas=DEMO,target='57'),
                         json.loads(Path(__file__).with_name('exemplo013.json').read_text()))
