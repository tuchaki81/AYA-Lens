import unittest
from itertools import combinations
import lens022 as l
from protocol002 import validate


def fixture(stem):
    return l.read(l.HERE/(stem+'022.json'))


class Inheritance(unittest.TestCase):
    def setUp(self):
        self.seed = fixture('seed')
        self.event = fixture('visit')

    def test_progression(self):
        rows = l.visit(self.seed,self.event)['rows']
        self.assertEqual([r['worlds'] for r in rows],[4,4,10])
        self.assertEqual([r['change'] for r in rows],['preserved','recovered','missing'])
        self.assertEqual(rows[0]['supports'],[['+24'],['+13','+15','+37'],
                                              ['+15','+37','?12','?23']])
        self.assertEqual(rows[1]['shortest_programs'],[['flip']])
        self.assertIsNone(rows[2]['minimum_size'])

    def test_portable(self):
        seed = l.inherit(self.seed,self.event)
        self.assertEqual(seed,fixture('portable'))
        r = l.visit(seed,fixture('empty'))['rows'][0]
        self.assertEqual((r['worlds'],r['verdict'],r['change']),(120,'unknown','recovered'))
        self.assertEqual(r['supports'],[['?24']])
        self.assertFalse(l.generate(['flip'],set(),set())[0])
        self.assertFalse(l.generate([],set(),{'24'})[0])

    def test_no_authority(self):
        r = l.visit(dict(self.seed,use='residue'),self.event)['rows'][-1]
        self.assertEqual((r['worlds'],r['verdict'],r['change']),(10,'unknown','recovered'))
        self.assertEqual(r['supports'],[['?24']])

    def test_conflict(self):
        e = dict(self.event,observed=['12','13','23'],ideas=[],forget=['23'])
        rows = l.visit(self.seed,e)['rows']
        self.assertEqual(rows[0]['status'],'conflict')
        self.assertNotIn('verdict',rows[0])
        self.assertGreater(rows[1]['worlds'],0)

    def test_lineage(self):
        child = l.compose(self.seed,'association','complement','child')
        bundle = l.visit(child,self.event)
        for node in bundle['lineage']:
            validate(node)
        self.assertTrue(l.verify(bundle))
        self.assertEqual(bundle['steps'],['dream','flip'])
        bundle['lineage'][0]['body']['task'] = 'changed'
        self.assertFalse(l.verify(bundle))

    def test_reject(self):
        for left,right in [('association','unknown'),('hybrid','hybrid')]:
            with self.assertRaises(ValueError):
                l.compose(self.seed,left,right,'new')
        for key,value in [('steps',['exec']),('ideas',['21']),('parents',['association']),
                          ('steps',['dream']*7),('observed',['24'])]:
            seed = fixture('seed')
            seed['nodes'][0][key] = value
            with self.assertRaises(ValueError):
                l.compile_seed(seed)
        with self.assertRaises(ValueError):
            l.visit(self.seed,dict(self.event,ideas=['57']))

    def test_path_requires_evidence(self):
        self.assertFalse(l.generate(['path'],set(),{'13','15','37'})[0])
        self.assertIn('57',l.generate(['path'],{'13','15','37'},set())[0])
        self.seed['nodes'][0]['steps'] = ['path']
        with self.assertRaises(ValueError):
            l.inherit(dict(self.seed,use='association'),self.event)

    def test_transport(self):
        for d in [2,3,18]:
            r = l.transfer(self.seed,d)
            self.assertEqual(r['seed'],self.seed)
            self.assertEqual(r['hops'],r['symbols']*(d-1)*6)
        self.assertEqual(l.transfer(self.seed,18,7)['status'],'unavailable')

    def test_matched(self):
        a = [0,2,2,1,4]
        for k in range(1,len(a)+1):
            values = [max(s) for s in combinations(a,k)]
            self.assertAlmostEqual(l.expected(a,k),sum(values)/len(values))

    def test_reproduction(self):
        r = l.benchmark(self.seed)
        self.assertEqual(r,fixture('results'))
        self.assertEqual(len(set(map(tuple,r['bases']))),120)
        self.assertNotIn(sorted(l.BASE),r['bases'])
        for counts in r['loss'].values():
            self.assertEqual(sum(counts.values()),64)
        for stats in r['planning'].values():
            self.assertLessEqual(stats['solved'],r['planning']['@all']['solved'])
