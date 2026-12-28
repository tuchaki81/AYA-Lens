import unittest
from unittest.mock import patch
from itertools import combinations
from geometry003 import (audit, MAP, CYCLES, encode, decode, infer, markers,
                         completions, EB, R, F, D, review)
from channel003 import channel
from lens003 import donor, trial, reference, read_events, pack, unpack, EDGES


class Lens003(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(audit(),dict(points=62,cycles=10,maps=6,states=18))
        edges=set(map(tuple,D['links']))
        for p in F+[R]:
            self.assertEqual(sorted(p),list(range(62)))
            self.assertEqual({tuple(sorted(62*(i//62)+p[i%62] for i in e)) for e in edges},edges)
        for i in range(62):
            for f in F:
                self.assertEqual(i,f[f[i]])
        self.assertEqual(sum(len(completions(frozenset(EB-set(pair))))==2
                             for pair in combinations(EB,2)),3)

    def test_half_turn(self):
        for f in range(3):
            a,b,_=markers(f,0)
            self.assertEqual(infer(a,b,None),[(f,0),(f,3)])
            self.assertEqual(infer(a,b,1),[(f,3)])

    def test_review_capacity(self):
        self.assertEqual(len(review(0,{1,3},set())[0]),2)
        self.assertEqual(len(review(0,{1,3},{3})[0]),1)

    def test_correction(self):
        x=tuple(range(12))
        for ids in CYCLES+[range(5)]:
            y=encode(x)
            for i in ids:
                y[i]+=2
            self.assertEqual(decode(y),x)
        self.assertIsNone(decode([-1]*62))

    def test_symbols(self):
        for e in EDGES:
            for b in [False,True]:
                self.assertEqual(unpack(pack(e,b)),[e,b])

    def test_controls(self):
        for mode in ('split','stale','copies','cycle','clean'):
            self.assertEqual(channel(11,23,scenario=mode)[0],11)
        for mode in ('copies','stale'):
            self.assertEqual(channel(11,23,{8},mode)[0],12)
        self.assertIsNone(channel(11,23,{12},'split')[0])
        self.assertIsNone(channel(11,23,scenario='phase_loss')[0])
        self.assertEqual(channel(11,23,scenario='coherent_error')[0],12)
        self.assertTrue(any(x['swapped'] for x in channel(12,23,scenario='transition')[1]))

    def test_exchange(self):
        batch,base,_=donor(2812,2)
        for item in batch['items']:
            self.assertNotIn('response',item['body']['content']['text'])
        with self.assertRaises(ValueError):
            list(read_events(batch,2813,2))
        s,trace=trial(batch,2812,2)
        self.assertEqual(len(trace),30)
        self.assertEqual(s['channel'],{'faithful':6})
        self.assertEqual(s['comparisons']['direct002']['changed'],0)
        self.assertEqual(s['metrics']['direct002']['resolutions'],base['memory']['resolved_correctly'])
        batch['items'][0]['body']['task']='8'
        with self.assertRaises(ValueError):
            trial(batch,2812,2)

    def test_blind_interface(self):
        batch,_,_=donor(2813,1)
        def participant(p,adapter):
            self.assertEqual(set(p),{'task','observed','target','facts','votes','options'})
            return dict(reference(p),note='Two cube interpretations may remain possible.')
        with patch('lens003.ask',participant):
            s,_=trial(batch,2813,1,'mock')
        self.assertEqual(s['metrics']['lens003']['icoer_n'],3)
