import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import lens015 as l


class Unified(unittest.TestCase):
    def test_unrestricted(self):
        for p in l.PAIRS:
            self.assertEqual(l.plan(l.WORLDS,p,2),l.choose(l.WORLDS,p,frozenset(l.PAIRS),2))

    def test_gates(self):
        a = l.visit(ideas=['12','23'])
        b = l.visit(ideas=['12','23'],off=l.GATES)
        self.assertEqual(a['state'],b['state'])
        self.assertIsNone(b['diagnostic']['joint']['next_pair'])
        self.assertEqual(a['diagnostic']['joint']['next_pair'],'25')
        self.assertEqual(a['diagnostic']['verdict'],'unknown')
        self.assertTrue(a['diagnostic']['proposed_by'])
        with self.assertRaises(ValueError):
            l.visit(off=['invalid'])

    def test_verdict(self):
        d = l.visit(verdict='yes',confidence=.75)['diagnostic']
        self.assertTrue(d['participant']['overclaim'])
        self.assertEqual(d['participant']['brier'],.5625)
        d = l.visit(observed=['57'],verdict='unknown',confidence=.8)['diagnostic']
        self.assertTrue(d['participant']['underclaim'])
        self.assertIsNone(d['joint']['next_pair'])
        with self.assertRaises(ValueError):
            l.visit(verdict='yes',confidence=1.1)

    def test_history(self):
        with tempfile.TemporaryDirectory() as d:
            path = str(Path(d)/'a.db')
            a = l.visit(path,ideas=['12','23'])
            with self.assertRaises(ValueError):
                l.visit(path,absent=['13'])
            b = l.visit(path,ideas=['25'])
            self.assertEqual(b['parents'],[a['event_id']])
            self.assertEqual(b['state']['visit'],2)
            self.assertTrue(b['diagnostic']['contributors']['recall']['candidates'])
            db = sqlite3.connect(path)
            with db:
                db.execute("UPDATE aya015 SET event=replace(event,'workshop','changed')")
            db.close()
            with self.assertRaises(ValueError):
                l.visit(path)

    def test_delivery_failure(self):
        with patch.object(l,'delivery',return_value=False):
            r = l.simulate('57',l.WORLDS[0],None,True)
            self.assertEqual(r['lost'],1)
            self.assertFalse(r['solved'])

    def test_public_results(self):
        data = json.loads(Path(__file__).with_name('results015.json').read_text())
        for name, warm in [('first',False),('return_visit',True)]:
            r = l.benchmark(warm)
            self.assertEqual(r,data[name])
            self.assertEqual(r['cases'],90)
            self.assertEqual(r['results']['direct']['014_unrestricted']['queries'],122)
            for arms in r['results'].values():
                self.assertTrue(all(not a['wrong'] for a in arms.values()))

    def test_no_leak(self):
        for target in l.PAIRS:
            runs = [l.simulate(target,g,frozenset(l.PAIRS),False) for g in l.WORLDS]
            self.assertEqual(len({tuple(r['queries'][:1]) for r in runs}),1)
            self.assertTrue(all(target not in r['queries'] for r in runs))
