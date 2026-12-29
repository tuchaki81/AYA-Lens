import csv
from collections import Counter
from itertools import combinations
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import lens002
import lens023 as l
from protocol002 import validate


class Counting(unittest.TestCase):
    def test_transport_units(self):
        labels = Counter()
        with patch.object(lens002,'transport',wraps=lens002.transport) as transport:
            for seed in range(2812,2822):
                _,log = lens002.evaluate(seed,30)
                labels.update(r['expected'] for r in log if r['stage']=='initial')
        self.assertEqual(labels,dict(yes=300,no=300,unknown=300))
        self.assertEqual(transport.call_count,1800)
        self.assertEqual(transport.call_count*3,5400)


class Activation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_data = l.benchmark()
        cls.report,cls.train,cls.test,cls.memory,cls.choices = cls.run_data

    def test_reproduction(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            l.write_outputs(folder,self.run_data)
            for path in folder.iterdir():
                self.assertEqual(path.read_text(),(l.HERE/path.name).read_text())
        with (l.HERE/'bases023.csv').open() as f:
            self.assertEqual(len(list(csv.DictReader(f))),2280)

    def test_original_totals(self):
        original = l.read(l.HERE/'results022.json')
        self.assertEqual([r['@all']['base'].split() for r in self.train],original['bases'])
        for name,stats in original['planning'].items():
            for key,value in stats.items():
                self.assertEqual(round(self.report['train'][name][key],4),value)
        r = self.report['train']['complement']
        self.assertEqual([r[k] for k in ('positive','ties','negative')],[59,29,32])

    def test_separation(self):
        train = {frozenset(r['@all']['base'].split()) for r in self.train}
        test = {frozenset(r['@all']['base'].split()) for r in self.test}
        self.assertEqual((len(train),len(test)),(120,120))
        for base in test:
            self.assertEqual(len(base),5)
            self.assertFalse(any(b<=base for b in train|{frozenset(l.BASE)}))
        with self.assertRaises(ValueError):
            l.learn(self.test)
        with self.assertRaises(ValueError):
            l.select(self.memory,set(next(iter(train))),'icoer')

    def test_selection_before_scoring(self):
        base = set(self.choices[0]['icoer']['base'])
        with patch.object(l,'hits',side_effect=AssertionError), \
             patch.object(l,'generate',side_effect=AssertionError), \
             patch.object(l,'compatible',side_effect=AssertionError):
            for policy in l.POLICIES:
                self.assertEqual(l.select(self.memory,base,policy),self.choices[0][policy])

    def test_live_replay(self):
        for rows,choices in zip(self.test,self.choices):
            base = set(rows['@all']['base'].split())
            m = l.compatible(base,set())
            for name,d in choices.items():
                total = 0
                self.assertEqual(set(d['base']),base)
                for t in l.PAIRS:
                    if l.classify(m,t)!='unknown':
                        continue
                    a = l.activate(d,t)
                    self.assertNotIn(t,a['eligible'])
                    if d['active']=='off':
                        self.assertFalse(a['eligible'])
                    total += a['solvable_worlds']
                self.assertEqual(total,rows['@'+name]['solved'])
                self.assertLessEqual(total,rows['@all']['solved'])

    def test_lineage(self):
        for policy in l.POLICIES:
            known = set()
            for n in l.receipt(self.memory,self.choices[0][policy])['nodes']:
                validate(n)
                self.assertTrue(set(n['body']['parents'])<=known)
                known.add(n['id'])

    def test_random_control(self):
        scores = [0,1,1,2,5]
        for k in range(1,6):
            values = [max(c) for c in combinations(scores,k)]
            self.assertEqual(l.random_max(scores,k),l.Fraction(sum(values),len(values)))
        self.assertEqual(l.random_max(scores,0),0)
