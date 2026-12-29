import copy
import json
from pathlib import Path
import unittest

import lens017 as l


def answer(mode, session, chain=None):
    p = l.packet(l.SEED,mode,chain or l.sample())
    f = p['response']
    f.update(session=session,exposure='synthetic test')
    for k,items in p['items'].items():
        for i,item in enumerate(items):
            f['answers'][k][i].update(verdict=l.heuristic(item,True),confidence=.8)
    return f


class Transfer(unittest.TestCase):
    def test_public(self):
        root = Path(__file__).parent
        self.assertEqual(json.loads((root/'results017.json').read_text()),l.benchmark())
        for m in ('none','card','history'):
            self.assertEqual(json.loads((root/(m+'017.json')).read_text()),l.packet(l.SEED,m,l.sample()))

    def test_matched(self):
        c = l.sample()
        base = l.packet(52,'none',c)
        for mode in l.MODES:
            packet = l.packet(52,mode,c,'demo-3' if mode=='self' else 'reader')
            self.assertEqual(base['items'],packet['items'])
            self.assertNotIn('truth',str(packet['items']))
        with self.assertRaises(ValueError):
            l.payload('peer',c,'demo-3')
        with self.assertRaises(ValueError):
            l.payload('self',c,'reader')
        self.assertEqual(l.payload('peer',c,'reader'),l.payload('self',c,'demo-3'))

    def test_order(self):
        c = l.sample()
        r = l.record(l.SEED,'card',c,'',answer('card','one'))
        self.assertEqual(r['invariant'],9)
        self.assertEqual(r['blocks']['cube'],r['blocks']['relabeled'])
        with self.assertRaises(ValueError):
            l.record(l.SEED,'history',c,'',answer('card','one'))
        f = answer('card','one')
        f['answers']['cube'][0]['confidence'] = 2
        with self.assertRaises(ValueError):
            l.record(l.SEED,'card',c,'',f)

    def test_provenance(self):
        c = l.sample()
        self.assertTrue(l.audit(c)[1]['counterexample'])
        with self.assertRaises(ValueError):
            l.audit(c[1:])
        bad = copy.deepcopy(c)
        bad[-1]['body']['agent']='other'
        with self.assertRaises(ValueError):
            l.audit(bad)
        alternate = l.append(c[:1],l.audit(c)[-1],'4')
        self.assertEqual(len(l.audit(alternate)),2)
        self.assertEqual(len(c),3)

    def test_trend(self):
        c = l.sample()
        forms = [answer('none','zero')]+[answer('card',str(i),c[:i]) for i in range(1,4)]
        forms[0]['answers']['cube'][0]['verdict']='unknown'
        r = l.longitudinal(c,l.SEED,forms)
        for i,row in enumerate(r['generations'],1):
            self.assertEqual(row['trial']['generation'],i)
            self.assertAlmostEqual(row['gain_per_bit']*row['trial']['bits'],row['delta'])
        forms[1]['session']='zero'
        with self.assertRaises(ValueError):
            l.longitudinal(c,l.SEED,forms)

    def test_sizes(self):
        b = l.benchmark()['bits']
        self.assertEqual(b['none'],0)
        for a,z in zip(['retain25','retain50','retain75','card'],['retain50','retain75','card','history']):
            self.assertLess(b[a],b[z])
