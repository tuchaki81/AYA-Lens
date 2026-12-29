from pathlib import Path
from tempfile import TemporaryDirectory
import csv
import json
import unittest

from chromatic014 import (Y, GROUPS, R, CUBES, FACES, activate, address, describe,
                          frame_valid, mix, restore, rgb, terminals, turn)
from lens014 import DEMO, benchmark, transport, visit

ROOT=Path(__file__).parent


class Chromatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=benchmark()
        cls.old=json.loads((ROOT/'dcd001-architecture.json').read_text())

    def test_source(self):
        for row in self.old['states']:
            n=row['Y']
            self.assertEqual((row['RGB'],row['color'],row['antagonist']),
                             (rgb(n),describe(n)['name'],9-n))
            self.assertEqual(address(rgb(n)),n)
            self.assertIn(n,GROUPS['RGBW' if row['tetra']=='A' else 'CMYK'])
        self.assertEqual(describe(1)['cmyk'],'0001')
        self.assertEqual(describe(8)['cmyk'],'0000')
        self.assertEqual(mix([5,3,2]),8)
        self.assertEqual(mix([4,6,7],True),1)

    def test_crosswalk(self):
        mapping=self.data['crosswalk']['old_index_to_V']
        self.assertEqual({frozenset(mapping[i]-1 for i in c) for c in self.old['cubes']},
                         set(map(frozenset,CUBES)))
        edges={r['W']:r['F'] for r in self.data['crosswalk']['faces']}
        def code(p):
            f,n,s,c=p
            return f'F{edges[f]:02}-Y{n}-{s}-{"RGB".index(c)+1}'
        self.assertEqual({(code(a),code(b)) for a,b in terminals()},
                         {(r['src'],r['dst']) for r in self.old['example_internal_arcs']})
        self.assertEqual([self.data[k] for k in ('ports','terminals','links')],[48,144,72])

    def test_imported_trials(self):
        for name,key in [('face-failures','face_failures'),('parity','parity')]:
            with (ROOT/f'dcd001-{name}.csv').open() as f:
                original=list(csv.DictReader(f))
            self.assertEqual(len(original),len(self.data[key]))
            for row,result in zip(original,self.data[key]):
                for k,v in row.items():
                    self.assertAlmostEqual(float(v),result[k])

    def test_phase(self):
        self.assertEqual([turn(1,p) for p in range(6)],[1,2,4,8,7,5])
        self.assertEqual([R[i-1]+1 for i in (9,10,17,18,19,14)],[10,17,18,19,14,9])
        for n in Y:
            self.assertEqual(R[n-1]+1,turn(n))
            self.assertEqual(turn(n,3),9-n)
            self.assertEqual(turn(n,6),n)
        self.assertFalse(frame_valid([1,1,2,2,7,7,8,8],0))
        self.assertTrue(frame_valid(Y,0))
        self.assertEqual(self.data['orientations'],[48,6,1])
        self.assertEqual(self.data['pair_classes'],[12,12,4])

    def test_activation(self):
        self.assertEqual(self.data['cross_scale_triples'],360)
        for n in Y:
            trio=[v for pair in FACES.values() if n in pair for v in pair if v!=n]
            self.assertEqual(activate(trio),n)
        for bad in ([1,1,4],[1,2,4],[1,2],[9,10,17]):
            with self.assertRaises(ValueError):
                activate(bad)

    def test_paths(self):
        for r in self.data['routes']:
            self.assertEqual((r['paths'],r['face_sequences']),(640,10))
            self.assertEqual(r['per_cube'],[32]*5)
            self.assertEqual(list(r['rgb_traces'].values()),[8]*4)
            self.assertEqual(r['same_family'],0 if r['polar'] else 128)
            self.assertEqual(r['mixed'],96 if r['polar'] else 192)

    def test_erasure(self):
        self.assertEqual(restore('0?0','101')['vertex'],3)
        self.assertEqual(restore('0?0','1?1')['status'],'unknown')
        self.assertEqual(restore('010','010')['status'],'conflict')
        self.assertEqual(transport(DEMO,drop=[1])['available'],transport(DEMO)['available'])
        self.assertFalse(transport(DEMO,drop=[1,4])['available'])
        self.assertEqual(sum(x['recovered'] for x in self.data['erasure_trials']),216)

    def test_control(self):
        r=visit(ideas=DEMO)
        self.assertEqual(r['control']['nucleus']['parents'],r['chromatic']['parents'])
        for p in range(6):
            t=visit(ideas=DEMO,phase=p,channels='G')
            self.assertEqual(t['worlds'],6)
            self.assertEqual(len(t['chromatic']['enabled_outputs']),24)
            self.assertTrue(t['chromatic']['blocked'])
        with self.assertRaises(ValueError):
            transport(DEMO,channels='K')

    def test_memory(self):
        with TemporaryDirectory() as d:
            db=Path(d)/'memory.db'
            visit(db,ideas=DEMO)
            with self.assertRaises(ValueError):
                visit(db,observed=['36'])
            b=visit(db,absent=['25'])
            self.assertEqual(b['visit'],2)
            self.assertIn('57',b['chromatic']['recall'])
            c=visit(db,absent=['45'])
            self.assertEqual(c['chromatic']['changes']['57'],['unknown','yes'])

    def test_reference(self):
        self.assertEqual(self.data,json.loads((ROOT/'results014.json').read_text()))
