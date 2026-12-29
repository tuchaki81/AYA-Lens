import json
import subprocess
import sys
import unittest

import lens026 as l
import planning026 as p
from protocol002 import validate


class Unified(unittest.TestCase):
    def setUp(self):
        self.event = l.read(l.HERE/'visit026.json')

    def test_catalog(self):
        self.assertEqual(len(l.catalog()),25)
        for row in l.catalog():
            for field in ('study','script'):
                self.assertTrue((l.HERE/row[field]).is_file(),row)
        subprocess.run([sys.executable,str(l.HERE/'lens026.py'),'--native','025','--help'],
                       stdout=subprocess.DEVNULL,check=True)

    def test_trace(self):
        r = l.visit(self.event)
        self.assertEqual([s['id'] for s in r['steps']],list(l.ALL))
        self.assertEqual((r['diagnostic']['worlds_before'],r['worlds']),(12,6))
        self.assertIsNone(r['diagnostic']['participant'])
        for n in r['narratons']:
            validate(n)
        wire = json.loads(json.dumps(r))
        l.verify(wire)
        wire['steps'][0]['output']['verdict'] = 'yes'
        with self.assertRaises(ValueError):
            l.verify(wire)

    def test_answers(self):
        a = dict(before=dict(verdict='yes',confidence=1),after=dict(verdict='unknown',confidence=.9))
        d = l.visit(dict(self.event,answers=a))['diagnostic']
        self.assertEqual(d['accuracy_change'],1)
        self.assertAlmostEqual(d['brier_change'],-.99)

    def test_order(self):
        r = l.visit(self.event,'free',[25,10,25])
        self.assertEqual(r['steps'][0],r['steps'][2])
        self.assertEqual(r['steps'][1],l.visit(self.event,'individual',[10])['steps'][0])
        self.assertNotIn('57',r['diagnostic']['sources'])

    def test_reject(self):
        with self.assertRaises(ValueError):
            l.visit(dict(self.event,ideas=['57']))
        with self.assertRaises(ValueError):
            l.visit(self.event,'free',[26])
        r = l.visit(dict(observed=['12','13','23'],target='57'))
        self.assertEqual((r['verdict'],r['steps']),('conflict',[]))

    def test_signed(self):
        r = l.visit(dict(self.event,absent=['25','45']))
        self.assertEqual((r['verdict'],r['worlds']),('yes',4))
        self.assertNotIn('plan',r['diagnostic'])
        with self.assertRaises(ValueError):
            l.resume(r,'idea')

    def test_returns(self):
        r = l.visit(self.event)
        self.assertEqual(r['diagnostic']['plan']['query'],'28')
        for reply,n in [('idea',6),('yes',2),('no',4)]:
            new = l.resume(r,reply)
            self.assertEqual(new['worlds'],n)
            self.assertEqual(new['event']['previous']['parent'],r['narratons'][-1]['id'])
            l.verify(new)

    def test_fallback(self):
        for y,t,m in p.tasks([next(p.additional()),{'13','15','24','37'}]):
            a = l.visit(dict(observed=sorted(y),target=t),'adaptive')['diagnostic']['plan']
            b = p.cascade(y,set(),t,'all')
            self.assertEqual(a['solved'],b['solved'])
            self.assertLessEqual(a['scored'],b['scored'])

    def test_results(self):
        results = l.read(l.HERE/'results026.json')
        self.assertEqual(p.benchmark(p.unseen()),results['replay025'])
        self.assertEqual(p.benchmark(p.additional()),results['fresh026'])
        self.assertEqual(l.pooled(p.additional()),results['integral'])
