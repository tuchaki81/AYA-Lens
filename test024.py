import unittest

import lens024 as l
from lens010 import imagine
from protocol002 import validate


class Inquiry(unittest.TestCase):
    def setUp(self):
        self.event = l.read(l.HERE/'visit024.json')

    def test_prune(self):
        a,b,c = l.visit(self.event)['rows']
        self.assertEqual(a['tree'],imagine(l.BASE|{'12','23'},2))
        self.assertEqual(b['lost'],['dream:25+27'])
        self.assertEqual([r['worlds'] for r in (a,b,c)],[6,6,24])
        self.assertEqual([r['status'] for r in (a,b,c)],['anchored','partial','orphan'])
        self.assertEqual(a['dream_curiosity']['query'],'25')
        self.assertEqual(b['dream_curiosity']['query'],'45')
        self.assertEqual(a['policies'],b['policies'])
        self.assertEqual(a['entropy'],b['entropy'])
        self.assertIsNone(c['dream_curiosity'])

    def test_tombstones(self):
        blocked = ['15','17','25','27','35','37']
        r = l.visit(dict(self.event,prune=blocked))['rows'][1]
        self.assertEqual(r['status'],'association_orphan')
        self.assertEqual(set(r['routes']),{'flip:24','path:5137'})
        for k,v in r['tree'].items():
            self.assertNotIn(k,blocked)
            for pair in v['parents']:
                self.assertFalse(set(pair)&set(blocked))

    def test_regeneration(self):
        bundle = l.visit(l.read(l.HERE/'regenerate024.json'),trial='24')
        a,b,c,d = bundle['rows']
        self.assertEqual(a['routes'],['flip:25'])
        self.assertEqual(c['status'],'orphan')
        self.assertEqual(d['status'],'regenerated')
        self.assertEqual(d['first_seen'],['dream:24+27','dream:46+67'])
        self.assertEqual((c['worlds'],d['worlds']),(18,18))
        self.assertEqual(c['verdict'],d['verdict'])
        parent = []
        for node in bundle['narratons']:
            validate(node)
            self.assertEqual(node['body']['parents'],parent)
            parent = [node['id']]

    def test_inheritance(self):
        empty = dict(self.event,observed=[],ideas=[],prune=[],forget=[])
        question = l.read(l.HERE/'question024.json')
        r = l.visit(empty,question)['rows'][0]
        self.assertEqual((r['worlds'],r['verdict'],r['status']),(120,'unknown','orphan'))
        with self.assertRaises(ValueError):
            l.visit(empty,dict(question,observed=['24']))
        with self.assertRaises(ValueError):
            l.visit(empty,trial='57')

    def test_conflict_and_refutation(self):
        conflict = l.visit(dict(self.event,absent=['15']))['rows'][0]
        self.assertEqual(conflict['verdict'],'conflict')
        self.assertNotIn('policies',conflict)
        r = l.visit(dict(self.event,observed=['15','17','24'],forget=[]))['rows'][0]
        self.assertEqual(r['verdict'],'no')
        self.assertIn('flip:24',r['routes'])

    def test_risk(self):
        a = l.visit(self.event)['rows'][0]['policies']
        self.assertEqual(a['minimax']['query'],'23')
        self.assertEqual(a['minimax']['gain'],0)
        self.assertEqual(a['hybrid']['query'],'18')
        self.assertEqual(a['curiosity']['worst'],5)
        self.assertEqual(a['minimax']['worst'],3)

    def test_routes(self):
        for depth in range(2,19):
            q = l.packet('47')
            self.assertEqual(l.transport(q,depth)['question'],q)
            self.assertEqual(l.transport(q,depth,1)['status'],'unavailable')

    def test_benchmark(self):
        r = l.benchmark()
        self.assertEqual(r,l.read(l.HERE/'results024.json'))
        self.assertEqual(r['original']['tradeoffs'],165)
        self.assertEqual(r['original']['policies']['coverage']['solved'],6796)
        self.assertEqual(r['fresh']['policies']['hybrid']['zero_gain_queries'],0)
        old = {tuple(sorted(b)) for b in l.held_out(list(l.cases()))}
        new = set(map(tuple,r['fresh']['bases']))
        self.assertEqual(len(new),120)
        self.assertFalse(new & old)
        loss = r['loss']
        self.assertEqual(loss['orphan']+loss['survived'],loss['trials'])
        self.assertEqual(loss['available_hints'],22*loss['orphan'])
