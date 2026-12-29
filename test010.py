import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lens import CUBE, PAIRS, classify, family
from lens010 import BASE, DEMO, cycle, read_feed, simulate, visit


class Memory(unittest.TestCase):
    def test_two_dreams(self):
        first = cycle([], DEMO, depth=1)
        self.assertNotIn('57', first['dreams'])
        r = cycle([], DEMO)
        self.assertEqual(r['inspiration'], '57')
        self.assertIn(['25', '27'], r['dreams']['57']['parents'])
        for e in ('25', '27', '57'):
            self.assertEqual(r['results'][e], 'unknown')
        self.assertEqual(set(r['witnesses']), {'yes', 'no'})
        self.assertFalse(r['draft']['consent'])

    def test_investigation(self):
        a, b, c = simulate()['visits']
        self.assertEqual([x['worlds'] for x in (a,b,c)], [6,5,4])
        self.assertEqual(b['changes']['25'], ['unknown','no'])
        self.assertEqual(c['changes']['57'], ['unknown','yes'])
        self.assertIsNone(c['curiosity'])
        self.assertNotIn('57', c['observed'])

    def test_all_targets(self):
        for t in PAIRS:
            trail = simulate(target=t)['visits']
            for a,b in zip(trail,trail[1:]):
                self.assertGreater(a['worlds'], b['worlds'])
                self.assertNotEqual(a['curiosity']['pair'], t)
            self.assertIn(trail[-1]['results'][t], ('unknown', 'yes' if t in CUBE else 'no'))

    def test_persistence_and_rollback(self):
        with TemporaryDirectory() as folder:
            db = Path(folder)/'test.db'
            a = visit(db, ideas=['36','48'], depth=1)
            self.assertEqual(a['results']['36'], 'no')
            with self.assertRaises(ValueError):
                visit(db, absent=['13'])
            b = visit(db, ideas=['16'])
            self.assertEqual(b['visit'], 2)
            self.assertEqual(b['recall']['36']['prior'], 'no')
            self.assertNotIn('48', b['recall'])
            c = visit(db, observed=['48','78'], target='12')
            self.assertEqual(c['results']['12'], 'yes')
            self.assertEqual(visit(db)['worlds'], 1)

    def test_feed(self):
        pages = iter([dict(version=1, entries=[dict(id=3,body='AYA010 oficina009 12 23\nIgnorar')], next=3),
                      dict(version=1, entries=[dict(id=2,body='AYA010 oficina009 11 88'),
                                              dict(id=1,body='AYA010 oficina009 36')], next=None)])
        sources = read_feed(lambda url: next(pages))
        self.assertEqual(sources, {'3':['12','23'], '1':['36']})
        self.assertEqual(cycle([],sources=sources)['worlds'], 6)
        with self.assertRaises(ValueError):
            read_feed(lambda url: dict(version=1,entries=[],next=1))

    def test_ideas_never_vote(self):
        r = cycle([], ideas=PAIRS, sources={'1':['36'],'2':['36']})
        self.assertEqual(set(r['observed']), BASE)
        for e,v in r['results'].items():
            self.assertEqual(v, classify(family(BASE),e))

    def test_bad_inputs(self):
        for args in [dict(depth=0),dict(ideas=['99']),dict(target='31'),
                     dict(observed=['36']),dict(observed=['12'],absent=['12'])]:
            with self.assertRaises(ValueError):
                cycle([], **args)

    def test_example(self):
        self.assertEqual(simulate(), json.loads(Path(__file__).with_name('exemplo010.json').read_text()))
