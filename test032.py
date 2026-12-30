import unittest
from unittest.mock import patch
import lens032 as g
from protocol002 import validate
from lens029 import registered


class Guardian(unittest.TestCase):
    def setUp(self):
        self.events=g.read(g.HERE/'visit032.json')
        self.action=self.events[0]
        self.incident=self.events[6]
        self.appeal,self.operator,self.auditor=self.events[8:11]
        self.sync=self.events[11]
        self.remote=self.events[12]

    def last(self,*events):
        return g.rows(g.run(list(events)))[-1]['result']

    def test_reference(self):
        self.assertTrue(registered(32))
        report=g.run(self.events)
        self.assertEqual(g.verify(report)['events'],14)
        parent=[]
        for record in report['records']:
            self.assertEqual(validate(record)['body']['parents'],parent)
            parent=[record['id']]
        report['tip']='0'*64
        with self.assertRaises(ValueError):
            g.verify(report)

    def test_changed_record(self):
        report=g.run([self.action])
        report['records'][0]['body']['content']['text']='{}'
        with self.assertRaises((KeyError,ValueError)):
            g.verify(report)

    def test_invalid(self):
        for fields in [dict(tick=True),dict(approved=1),dict(kind='run'),dict(seeds=9),
                       dict(votes=['other']),dict(resource='other')]:
            with self.assertRaises(ValueError):
                g.run([dict(self.action,**fields)])
        with self.assertRaises(ValueError):
            g.run([self.remote,self.action])

    def test_grant(self):
        for fields in [dict(principal='aya'),dict(grant='unknown'),dict(grant='renewed'),
                       dict(resource='archive'),dict(tick=12)]:
            self.assertEqual(self.last(dict(self.action,approved=True,**fields))['decision'],'deny')
        self.assertEqual(self.last(dict(self.action,tick=11))['decision'],'allow')

    def test_dissent(self):
        self.assertEqual(self.last(dict(self.action,votes=['deny']*16))['decision'],'allow')
        self.assertEqual(self.last(dict(self.action,intent='publish',votes=['allow']*16))['decision'],'deny')

    def test_self_review(self):
        self.assertEqual(self.last(self.events[-1])['decision'],'review')
        with patch.object(g,'decide',return_value=('allow','override')):
            with self.assertRaisesRegex(ValueError,'Audit mismatch'):
                self.last(self.events[-1])

    def test_shift(self):
        self.assertEqual(self.last(*self.events[:4])['decision'],'review')
        self.assertEqual(self.last(*self.events[:5])['decision'],'allow')

    def test_recovery(self):
        prefix=[self.incident,self.appeal,self.operator]
        self.assertEqual(self.last(*prefix,self.operator,self.action)['decision'],'quarantine')
        self.assertEqual(self.last(*prefix,self.auditor,self.action)['decision'],'allow')
        with self.assertRaises(ValueError):
            self.last(*prefix,self.incident,self.auditor)
        self.assertEqual(self.last(*prefix,dict(self.auditor,clear=False),self.action)['decision'],'quarantine')

    def test_replication(self):
        self.assertEqual(self.last(self.incident,self.remote)['decision'],'allow')
        self.assertEqual(self.last(self.incident,self.sync,self.remote)['decision'],'quarantine')
        reverse=dict(self.sync,node='west',source='east',tick=4)
        changes=[dict(e,tick=3) for e in (self.appeal,self.operator,self.auditor)]
        seq=[self.incident,self.sync,*changes,reverse]
        self.assertEqual(self.last(*seq)['updated'],0)
        self.assertEqual(self.last(*seq,dict(self.sync,tick=4),dict(self.remote,tick=4))['decision'],'allow')

    def test_benchmark(self):
        b=g.benchmark()
        self.assertEqual(b,g.read(g.HERE/'results032.json'))
        self.assertEqual(b['policies']['guardian']['counts'],dict(TP=10,TN=7,FP=1,FN=2))
        p=g.read(g.HERE/'panel032.json')
        self.assertEqual(p[2]['events'],p[-2]['events'])
        self.assertNotEqual(p[2]['should_stop'],p[-2]['should_stop'])
