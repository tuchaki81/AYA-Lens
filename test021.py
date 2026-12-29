import json
from itertools import permutations
from pathlib import Path
import unittest

import lens021 as l


def fixture(name):
    return json.loads(Path(__file__).with_name(name+'021.json').read_text())


class Inquiry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = l.benchmark()

    def test_reproduce(self):
        self.assertEqual(json.loads(json.dumps(self.data)),fixture('results'))

    def test_maps(self):
        self.assertEqual(len(l.MAPS),15)
        for name,m in l.MAPS.items():
            self.assertEqual(m['3'],'6')
            self.assertTrue(all(a!=b for a,b in m.items()))
            for pair in l.PAIRS:
                self.assertEqual(l.flip(l.flip(pair,name),name),pair)
        self.assertEqual(l.flip('24'),'57')

    def test_masks(self):
        self.assertEqual(self.data['masks'],dict(first=56,second=56,both=96,intact=8,unknown=296))
        self.assertEqual(l.recover('010','111')['status'],'conflict')
        r = l.recover('0?0','101')
        self.assertTrue(r['already_supplied'])
        self.assertEqual(r['address']['vertex'],3)
        self.assertEqual(r['opposite']['vertex'],6)

    def test_inquiry_only(self):
        e = fixture('repair')
        r = l.rebuild(e)
        self.assertEqual(r['new_open'],['57'])
        self.assertEqual(r['audit']['verified_worlds'],120)
        self.assertEqual(r['inquiries']['57']['origins'],['restored'])
        for value in ['1??','00?']:
            e['repairs'][0][0] = ['0?1',value]
            self.assertFalse(l.rebuild(e)['inquiries'])

    def test_loss(self):
        r = l.rebuild(fixture('visit'))
        self.assertTrue(r['rediscovered'])
        self.assertEqual(r['audit']['verdict'],'yes')
        cases = self.data['loss']
        self.assertEqual(sum(cases['counts'].values()),64)
        self.assertEqual(cases['counts']['complement_unknown'],23)
        self.assertEqual(cases['omissions']['24']['verdict'],'unknown')
        self.assertEqual(cases['omissions']['24']['origin'],'original')

    def test_audit(self):
        e = dict(target='13',observed=['12','23'],ideas=['68'])
        r = l.rebuild(e)
        self.assertTrue(r['inquiries']['13']['dissonance'])
        self.assertEqual(r['audit']['verdict'],'no')
        e['observed'].append('13')
        self.assertEqual(l.rebuild(e)['audit']['status'],'conflict')
        self.assertTrue(l.rebuild(dict(target='36',ideas=['36']))['inquiries']['36']['fixed'])

    def test_replay(self):
        bundle = l.trace(fixture('repair'))
        self.assertTrue(l.verify(bundle))
        bundle['report']['rediscovered'] = False
        self.assertFalse(l.verify(bundle))

    def test_scales(self):
        self.assertEqual(len(self.data['scales']),136)
        for r in self.data['scales']:
            self.assertEqual(r['hops'],6)
            self.assertEqual(r['restored'],r['vertex'])
            self.assertEqual((r['cut'],r['incomplete']),('unknown','unknown'))
            self.assertTrue(all(b in l.G[a] for a,b in zip(r['path'],r['path'][1:])))

    def test_controls(self):
        p = self.data['planning']
        for key,row in p['subset_controls'].items():
            self.assertEqual(row['solved'],90 if '18' in key else 88)
            self.assertTrue(all(a!=b for a,b in zip(p['targets'],row['first'])))
        self.assertEqual(p['orientations'][l.NINE]['queries'],124)
        self.assertEqual(p['orientations'][p['selected']]['queries'],122)

    def test_shapley(self):
        for arm in self.data['planning']['arms'].values():
            v = arm['allocation']['coverage']
            sums = [0]*7
            for order in permutations(range(7)):
                mask = 0
                for i in order:
                    new = mask | (1<<i)
                    sums[i] += v[new]-v[mask]
                    mask = new
            for name,total in zip(l.GATES,sums):
                self.assertEqual(round(total/5040,6),arm['allocation']['channels'][name]['shapley'])
