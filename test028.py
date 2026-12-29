import copy
import unittest

import lens028 as l


class Mirror(unittest.TestCase):
    def test_sets(self):
        p,h = l.fixtures()
        self.assertEqual((len(p),len(h)),(26,12))
        self.assertEqual(len(set(map(l.digest,p+h))),38)
        self.assertEqual(len(set(l.CONFIGS)),128)
        with self.assertRaises(ValueError):
            l.audit([h[0]])

    def test_invalid(self):
        for e in [dict(target='57',observed=['57']),dict(target='57',observed=['12','13','23']),
                  dict(target='36',observed=[])]:
            with self.assertRaises(ValueError):
                l.normalize(e)

    def test_hidden_response(self):
        table = {c:'12' if 10 in c else '13' for c in l.CONFIGS}
        called = []
        def observe(i):
            called.append(i)
            return '12'
        m = l.identify([table,table],observe,[table])
        self.assertEqual(called,[0])
        self.assertEqual(len(m['compatible']),64)
        self.assertEqual(m['forecasts'],[dict(unanimous=True,query='12')])
        self.assertEqual(l.identify([table],lambda i:'23',[])['status'],'outside_model')

    def test_unseen(self):
        p,_ = l.fixtures()
        m = l.identify([],lambda i:None,[l.predictions(p[0])])
        self.assertEqual(l.grade(m,['28'])['abstained'],1)

    def test_published_return(self):
        records = l.verify(l.read(l.HERE/'return028.json'))
        self.assertEqual(records[:1],l.read(l.HERE/'results028.json'))
        r = records[0]['report']
        self.assertEqual(len(r['adaptive']['compatible']),32)
        self.assertEqual(r['adaptive']['evaluation']['correct'],12)
        self.assertEqual(r['fixed']['evaluation']['abstained'],4)
        self.assertEqual(records[1]['event']['add'],[r['challenge']['case']])
        self.assertEqual(records[1]['comparison'],dict(shared=38,added=1,changed=0,
                         compatible_before=32,compatible_after=16))
        self.assertEqual(records[1]['report']['outputs'][26],'25')

    def test_change(self):
        x = l.history([dict(add=[],disabled=[]),dict(add=[],disabled=[22])])
        self.assertEqual(x[-1]['comparison']['changed'],6)
        self.assertEqual(x[-1]['report']['mode'],'simulated removal')
        altered = copy.deepcopy(x[:1])
        altered[0]['report']['outputs'][0] = '57'
        with self.assertRaises(ValueError):
            l.verify(altered)
