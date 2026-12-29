import copy
import json
import unittest
from itertools import combinations
from pathlib import Path

import lens020 as m
from lens import WORLD
from protocol002 import loads


def load(name):
    return loads(Path(__file__).with_name(name+'020.json').read_text())


class Reconstruction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = m.replay(load('visits'))
        cls.steps = cls.report['steps']

    def test_trace(self):
        a,b,c = self.steps
        self.assertEqual([r['worlds'] for r in self.steps],[6,5,4])
        self.assertEqual([r['support'] for r in self.steps],[4]*3)
        self.assertIn(['25','45','57'],a['exclusive'])
        self.assertEqual(b['reactivated'],['25','45','57'])
        self.assertEqual(c['reactivated'],['45','57'])
        self.assertTrue(b['generated']['57']['all_associations_refuted'])
        self.assertEqual(c['residual_by_verdict'],dict(yes=['57'],no=['45'],unknown=['47']))
        self.assertEqual(c['generated']['57']['paths'],['5137'])
        self.assertIn('57',c['retained_after_origin_erasure']['after_deleting_ideas_and_records'])

    def test_exact(self):
        for row in self.steps:
            y,z = set(row['audit']['observed']),set(row['audit']['absent'])
            gs = [g for g in WORLD if y<=g and not z&g]
            self.assertEqual(len(gs),row['worlds'])
            for triple in row['exclusive']:
                self.assertTrue(all(len(g.intersection(triple))==1 for g in gs))
            for p,record in row['generated'].items():
                values = {p in g for g in gs}
                self.assertEqual(record['verdict'],{1:'yes' if True in values else 'no',2:'unknown'}[len(values)])

    def test_loss(self):
        loss = self.steps[-1]['loss']
        self.assertEqual(loss['minimal_certificates'],[['+13','+24','+37','-25','-45']])
        self.assertEqual(loss['remove_one']['+15'],dict(verdict='yes',dreamed=False,geometric=False))
        self.assertEqual(loss['remove_one']['+24'],dict(verdict='unknown',dreamed=True,geometric=True))
        self.assertEqual(loss['counts'],dict(yes=2,unknown=62))
        self.assertEqual(len(loss['rebuild_without_archive']),4)
        self.assertTrue(all(x['dream_level']==2 for x in loss['rebuild_without_archive']))

    def test_conflict_and_target_leak(self):
        cfg = dict(target='57',visits=[dict(observed=['57']),dict(absent=['57']),{}])
        a,b,c = m.replay(cfg)['steps']
        self.assertEqual(a['loss']['without_direct_target'],'unknown')
        self.assertEqual(b['audit']['status'],'conflict')
        self.assertNotIn('loss',b)
        self.assertEqual(a['worlds'],c['worlds'])
        self.assertEqual(c['verdict'],'yes')
        self.assertTrue(m.verify(m.replay(cfg)))

    def test_scales(self):
        data = m.multiscale()
        self.assertEqual(data,load('scales'))
        self.assertEqual(len(data[0]['skipped_rings']),10)
        self.assertEqual(len(data),19)
        self.assertEqual(len(m.cycle_family()),60)
        for layer in data[1:]:
            self.assertEqual(len(layer['projections']),20)
            for k,n,hits in [('1',120,120),('2',300,120),('3',400,0)]:
                row = layer['loss'][k]
                self.assertEqual((row['trials'],row['unique_graph'],row['all_opposites']),(n,hits,hits))

    def test_adjacent_loss(self):
        for links in m.cycle_family():
            for a,b in combinations(links,2):
                known = links-{a,b}
                count = sum(known<=g for g in m.cycle_family())
                self.assertEqual(count,1 if set(a)&set(b) else 2)

    def test_chain(self):
        self.assertEqual(self.report,load('results'))
        self.assertTrue(m.verify(self.report))
        edited = copy.deepcopy(self.report)
        edited['steps'][1]['support']=1
        self.assertFalse(m.verify(edited))
        self.assertEqual(self.report['narratons'][1]['body']['parents'],[self.report['narratons'][0]['id']])
