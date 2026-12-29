import json
import unittest

import lens026
import lens027 as l


class Reflection(unittest.TestCase):
    def setUp(self):
        self.case = l.read(l.DEFAULT)

    def test_original(self):
        trace = l.run(self.case, ['idea']*4, 'original')
        self.assertEqual([r['query'] for r in trace['steps']], ['28','18','28','28','28'])
        for r in trace['steps'][:3]:
            event = dict(self.case, ideas=r['ideas'])
            self.assertEqual(lens026.visit(event)['diagnostic']['plan'], r['original'])

    def test_repair_and_stop(self):
        trace = l.run(self.case,['idea']*10)
        steps = trace['steps']
        self.assertEqual([r['query'] for r in steps[:5]], ['28','18','48','78','25'])
        self.assertEqual(steps[-1]['status'],'exhausted')
        self.assertEqual(steps[-1]['verification']['solved'],2)
        self.assertEqual(trace['diagnostic']['repeated_splits'],0)
        self.assertTrue(all(r['worlds']==6 and r['verdict']=='unknown' for r in steps))
        self.assertTrue(any(r.get('origin') for r in steps))
        with self.assertRaises(ValueError):
            l.run(self.case,['idea']*11)
        self.assertEqual(l.run(self.case,['idea']*10+['check-yes'])['diagnostic']['verified_replies'],1)

    def test_skipped(self):
        a,b = l.run(self.case,['skip'])['steps']
        self.assertEqual(a['ideas'],b['ideas'])
        self.assertEqual(b['trigger'],'repeat')
        self.assertEqual(b['attempted'],['28'])
        self.assertTrue(b['paused_sources'])
        self.assertNotEqual(a['query'],b['query'])

    def test_two_routes(self):
        for seq,outcome in [('yes','yes'),('no yes','yes'),('no no','no'),
                            ('idea no','yes'),('idea yes yes','no'),('idea yes no','yes')]:
            trace = l.run(self.case,seq.split())
            self.assertEqual(trace['diagnostic']['verdict'],outcome)
            self.assertEqual(trace['steps'][-1]['attempts'],0)

    def test_check_destination(self):
        trace = l.run(self.case,['idea','idea','check-yes'])
        r = trace['steps'][2]
        self.assertEqual((r['query'],r['answered_pair']),('48','28'))
        self.assertEqual(trace['diagnostic']['verdict'],'yes')

    def test_replay(self):
        a = l.run(self.case,['idea','skip'])
        wire = json.loads(json.dumps(a))
        l.verify(wire)
        wire['steps'][0]['solved'] = 6
        with self.assertRaises(ValueError):
            l.verify(wire)

    def test_boundaries(self):
        conflict = dict(target='57',observed=['12','13','23'])
        self.assertEqual(l.run(conflict)['diagnostic']['verdict'],'conflict')
        for args in [(conflict,['yes']),(self.case,['skip']*33),
                     (dict(self.case,ideas=['57']),[]),(self.case,['invalid'])]:
            with self.assertRaises(ValueError):
                l.run(*args)

    def test_paired(self):
        results = l.benchmark()
        self.assertEqual(results,l.read(l.HERE/'results027.json'))
        self.assertEqual(results['policies']['adaptive']['repeat'],0)
        self.assertEqual(len(results['cases']),120)
        for item in results['cases']:
            self.assertTrue(all(item[k][1]<=item['verification'][1] for k in l.POLICIES))
