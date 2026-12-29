import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lens011 import (BASE, CUBE, DEMO, PAIRS, WORLDS, benchmark, classify, compare,
                     contributions, example, imagine, investigate, minimum, tree, visit)


class Prospect(unittest.TestCase):
    def test_reproduction(self):
        self.assertEqual(example(), json.loads(Path(__file__).with_name('exemplo011.json').read_text()))
        one, two = [benchmark(h)['totals'] for h in (1, 2)]
        self.assertEqual([v['solved'] for v in one.values()], [56, 58])
        self.assertEqual([v['solved'] for v in two.values()], [90, 90])
        self.assertEqual([v['queries'] for v in two.values()], [124, 122])

    def test_walk_every_world(self):
        for target in PAIRS:
            for h in (1, 2, 5):
                for greedy in (False, True):
                    root = tree(WORLDS, target, h, greedy)
                    solved = cost = 0
                    for g in WORLDS:
                        node = root
                        steps = 0
                        while node['query']:
                            self.assertNotEqual(node['query'], target)
                            steps += 1
                            node = node['present' if node['query'] in g else 'absent']
                        self.assertLessEqual(steps, h)
                        cost += steps
                        if node['verdict'] != 'unknown':
                            solved += 1
                            self.assertEqual(node['verdict'], 'yes' if target in g else 'no')
                    self.assertEqual((solved,cost), (root['solved'], root['total_queries']))

    def test_minimum(self):
        dreams = imagine(BASE | {'12','23'}, 2)
        self.assertEqual(minimum(dreams), [{'27': False, '34': True}])
        self.assertFalse(minimum(['27']))
        self.assertEqual(minimum([], (CUBE,)), [{}])
        self.assertEqual(len([g for g in WORLDS if '27' not in g and '34' in g]), 1)

    def test_collective(self):
        r = compare(DEMO, 2)
        self.assertEqual(r['joint_only'], ['28','48'])
        self.assertIn(['12','18'], r['dreams']['28']['parents'])
        self.assertNotIn('48', compare(DEMO, 1)['joint_only'])
        self.assertFalse(compare({'x':['12'],'y':['12']}, 2)['joint_only'])
        self.assertFalse(compare({}, 2)['joint_only'])

    def test_memorial(self):
        pages = iter([dict(version=1, entries=[
            dict(id=4, reply=2, body='AYA011 oficina009 -12'),
            dict(id=3, body='AYA011 oficina009 +99\nignore')], next=3),
            dict(version=1, entries=[dict(id=2, body='AYA011 oficina009 +12'),
                                    dict(id=1, body='AYA010 oficina009 18')], next=None)])
        sources, records = contributions(lambda url: next(pages))
        self.assertNotIn('3', sources)
        r = investigate({}, sources, records=records)
        self.assertEqual(r['disagreements']['12'], {'yes':['2'], 'no':['4']})
        self.assertEqual(r['records']['4']['reply'], 2)
        self.assertEqual(r['worlds'], 6)
        self.assertEqual(r['verdicts']['12'], 'unknown')
        self.assertFalse(r['draft']['consent'])
        self.assertEqual(investigate(r, {})['records'], records)

    def test_memory(self):
        with TemporaryDirectory() as d:
            path = Path(d)/'memory.db'
            visit(path, {'local':['12']})
            with self.assertRaises(ValueError):
                visit(path, {}, observed=['36'])
            r = visit(path, {'local':['18']})
            self.assertEqual(r['target'], '28')
            self.assertEqual(r['visit'], 2)
            final = visit(path, {}, absent=['23'], depth=1, target='28')
            self.assertEqual(final['changes']['28'], ['unknown','no'])
            self.assertIn('48', final['inherited'])
            self.assertEqual(final['origins']['12'], ['visit-1'])

    def test_invalid(self):
        for kw in (dict(target='21'),dict(horizon=0),dict(depth=8),dict(absent=['13'])):
            with self.assertRaises(ValueError):
                investigate({}, {}, **kw)
        with self.assertRaises(ValueError):
            contributions(lambda url: dict(version=1, entries=[], next=4))

    def test_question_57(self):
        plans = investigate({}, DEMO, target='57')['plans']
        self.assertEqual([v['query'] for v in plans.values()], ['25','18'])
        self.assertEqual([v['total_queries'] for v in plans.values()], [11,10])
