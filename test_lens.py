import unittest
from lens import *

class Checks(unittest.TestCase):
    def test_geometry(self):
        self.assertEqual(len(WORLD),120)
        for k,unique in [(1,12),(2,63),(3,188)]:
            self.assertEqual(sum(len(family(CUBE-set(c)))==1
                                 for c in combinations(CUBE,k)),unique)
        self.assertEqual(len(family(CUBE-{'12','78'})),2)

    def test_transport(self):
        for torus,size in [(True,96),(False,88)]:
            adj=network(torus)
            self.assertEqual(len(adj),64)
            self.assertEqual(sum(map(len,adj.values())),2*size)
            self.assertTrue(all(route(adj,i)[-1]==i for i in range(64)))

    def test_pairs(self):
        out,rows=run(12,5)
        self.assertEqual(len(rows),75)
        self.assertEqual(out['guided']['timeouts'],0)
        self.assertEqual(out['random']['timeouts'],0)
        self.assertEqual(len({(tuple(r['prompt']['observed']),r['prompt']['target'])
                              for r in rows}),45)
        for r in rows:
            self.assertNotIn('expected',r['prompt'])
            if r['path']:
                self.assertNotEqual(r['prompt']['target'],r['prompt']['receipt'][0])
        self.assertEqual(run(12,5),(out,rows))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            classify([],'12')
