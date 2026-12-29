import json
import unittest
from pathlib import Path

import lens018 as l


def read(name):
    return json.loads(Path(__file__).with_name(name+'018.json').read_text())


class Antipodes(unittest.TestCase):
    def test_reproduce(self):
        r = l.benchmark()
        self.assertEqual(r,read('results'))
        rows = r['blocks'].values()
        self.assertEqual(sum(a['matching'] for a in rows),5400)
        self.assertEqual(sum(a['heuristic'] for a in rows),3277)
        self.assertEqual(sum(a['underclaims'] for a in rows),2123)
        self.assertEqual(r['card_bits'],dict(poles=1712,pairing=3664,compact=1664))

    def test_negative(self):
        item = dict(shape='cube',poles='36',target='12',observed=[])
        r = l.solve(item)
        self.assertEqual(r['verdict'],'unknown')
        self.assertEqual(r['compatible'],120)
        for k,case in r['witnesses'].items():
            self.assertEqual('12' in case['edges'],k=='present')
        self.assertEqual(l.solve(dict(item,absent=['12']))['verdict'],'no')
        self.assertEqual(l.solve(dict(item,target='36'))['forced_antipodes'],['36'])
        for update in [dict(observed=['36']),dict(observed=['12'],absent=['12']),
                       dict(observed=['12','13','23']),dict(target='21'),dict(poles='33')]:
            with self.assertRaises(ValueError):
                l.solve(dict(item,**update))

    def test_duality(self):
        for n in (6,8):
            for a,b,holes,g in l.models(n,'14'):
                self.assertEqual(l.graph(a,b)-holes,g)
                self.assertEqual(l.graph(a,b)-g,holes)
                self.assertEqual(len(set(''.join(holes))),n)
                shape = 'cube' if n==8 else 'six-cycle'
                item = dict(shape=shape,observed=sorted(g),target='14',poles='14')
                r = l.solve(item)
                self.assertEqual(set(r['forced_antipodes']),holes)
                self.assertEqual(r['compatible'],1)
                self.assertFalse(r['open'])

    def test_shared(self):
        g = l.geometry()
        self.assertEqual(len(g['cubes']),5)
        self.assertTrue(all(r['exact'] and r['edges']==12 for r in g['cubes'].values()))
        self.assertEqual(len(g['shared']),10)
        self.assertTrue(all(r['confirmed'] for r in g['shared'].values()))
        self.assertEqual(len(g['colors']),8)
        for r in g['colors']:
            self.assertEqual(r['recovered'],r['source'])
            self.assertEqual(r['source']['vertex']+r['missing']['vertex'],9)
            self.assertEqual(len(r['source']['cmyk']),4)

    def test_limit(self):
        rings = l.geometry()['rings']
        self.assertEqual(len(rings),10)
        for row in rings.values():
            self.assertFalse(row['raw']['exact'])
            self.assertEqual(row['raw']['missing_per_vertex'],[4])
            for k in ('J','W'):
                self.assertTrue(row[k]['exact'])
                self.assertEqual(row[k]['edges'],6)

    def test_trials(self):
        lineage = l.prior.audit(read('lineage'))
        self.assertEqual([v['method'] for v in lineage],list(l.CARDS.values()))
        control = None
        for mode in ('none',*l.CARDS):
            packet = l.trial(mode,18001)
            self.assertEqual(packet,read(mode))
            self.assertEqual(packet['items'],read('none')['items'])
            form = packet['response']
            form.update(session=mode,exposure='synthetic')
            for rows in form['answers'].values():
                for row in rows:
                    row.update(verdict='unknown',confidence=.5)
            if control is None:
                control = form
            else:
                result = l.trial(mode,18001,100,form,control)
                self.assertEqual(result['delta'],0)
                with self.assertRaises(ValueError):
                    l.trial(mode,18001,50,form)
                with self.assertRaises(ValueError):
                    l.trial(mode,18001,100,form,dict(control,session=mode))
