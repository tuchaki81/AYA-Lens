import unittest
from unittest.mock import patch

import lens025 as l
from protocol002 import validate


class Bidirectional(unittest.TestCase):
    def setUp(self):
        self.event = l.read(l.HERE/'visit025.json')

    def test_dependency(self):
        r = l.reconstruct(self.event)
        self.assertEqual(r['intersection'],['24','25','46'])
        self.assertEqual(r['worlds'],18)
        self.assertEqual(r['verdict'],'unknown')
        self.assertIn(['46','26'],r['goal_tree']['24']['parents'])
        self.assertNotIn('24',r['independent_tree'])
        a = r['audit']['24']
        self.assertTrue(a['circular_if_used_as_proof'])
        self.assertEqual(a['forward_routes'],['dream:24+27','dream:46+67'])
        self.assertEqual(a['if_verified_present'],[8,'unknown'])
        self.assertEqual(a['if_verified_absent'],[10,'unknown'])
        self.assertIsNone(a['certificate'])
        self.assertEqual(r['icoer'],1)
        self.assertIsNone(r['target_certificate'])

    def test_screen(self):
        full = l.reconstruct(self.event)
        with patch.object(l,'origins',wraps=l.origins) as gen:
            r = l.reconstruct(self.event,True)
            self.assertEqual(r['audit'],full['audit'])
            self.assertIsNone(r['icoer'])
            self.assertEqual(gen.call_count,4)
            self.assertEqual(r['replay_count'],3)
            self.assertEqual(full['replay_count'],24)
            self.assertTrue(all(c.args[1]<=set(r['reverse']) for c in gen.call_args_list))

    def test_independent_certificate(self):
        yes = {'13','26','67'}
        c = l.certificate(yes,set(),'27')
        self.assertEqual(c['verdict'],'no')
        self.assertEqual(c['observed'],['26','67'])
        for e in c['observed']:
            self.assertEqual(l.classify(l.compatible(set(c['observed'])-{e},set()),'27'),'unknown')
        self.assertIsNone(l.certificate(yes,set(),'24'))

    def test_risk(self):
        r = l.evaluate_risk(self.event['risk'])
        self.assertEqual(r['balanced'],'18')
        a = r['audit']
        self.assertTrue(a['coverage']['false_consensus'])
        self.assertFalse(a['gain']['false_consensus'])
        self.assertEqual(a['worst']['winners'],['23'])
        self.assertEqual(a['coverage']['winners'],['18'])
        self.assertEqual(a['gain']['winners'],['25'])
        self.assertEqual({x['query']:x['resolution'] for x in r['choices']},
                         {'18':2/6,'25':1/6,'23':0})

    def test_tie(self):
        rows = [dict(query=q,total=1) for q in ('12','13')]
        a = l.ballot_check(rows,dict(coverage=['12','13']))['coverage']
        self.assertIsNone(a['false_consensus'])
        self.assertEqual(a['winners'],['12','13'])

    def test_conflict(self):
        self.assertEqual(l.reconstruct(dict(self.event,absent=['13']))['verdict'],'conflict')
        with self.assertRaises(ValueError):
            l.reconstruct(dict(self.event,observed=['47']))
        with self.assertRaises(ValueError):
            l.visit(dict(self.event,ideas=['47']))
        with self.assertRaises(ValueError):
            l.evaluate_risk(dict(self.event['risk'],queries=['57']))

    def test_lineage(self):
        previous = []
        for node in l.visit(self.event)['narratons']:
            validate(node)
            self.assertEqual(node['body']['parents'],previous)
            self.assertEqual(node['body']['group'],'lens025')
            previous = [node['id']]

    def test_transport(self):
        for d in range(2,19):
            self.assertEqual(l.roundtrip(d)['matches'],['24','46'])
            self.assertEqual(l.roundtrip(d,1)['status'],'unavailable')
            for outward in (True,False):
                self.assertEqual(l.send('18',d,outward)[0],'18')
                self.assertIsNone(l.send('18',d,outward,1)[0])

    def test_controls(self):
        r = l.benchmark()
        self.assertEqual(r,l.read(l.HERE/'results025.json'))
        self.assertEqual(len(set(map(tuple,r['bases']))),120)
        prior = {tuple(sorted(b)) for b in list(l.fresh())+list(l.held_out(list(l.cases())))}
        self.assertFalse(prior & set(map(tuple,r['bases'])))
        s = r['search']
        self.assertEqual(s['missed'],0)
        self.assertEqual(s['successful_all'],s['successful_screened'])
        self.assertEqual(s['yes']+s['no']+s['unknown'],s['successful_screened'])
        self.assertLess(s['screened_replays'],s['all_replays'])
        policies = r['risk']['policies']
        for row in policies.values():
            self.assertLessEqual(row['solved'],policies['coverage']['solved'])
            self.assertGreaterEqual(row['worst'],policies['minimax']['worst'])
