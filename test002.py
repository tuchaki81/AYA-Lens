import unittest
from unittest.mock import patch
from lens002 import *


class Checks002(unittest.TestCase):
    def test_certificate(self):
        self.assertEqual(len(certify()),6)
        data=json.loads(Path(__file__).with_name('dcd002.json').read_text())
        data['logical_reps'][2][0]=0
        with self.assertRaises(ValueError):
            certify(data)

    def test_recall(self):
        summary,log=evaluate(n=3)
        self.assertEqual(len(log),90)
        self.assertEqual(summary['delta_after_before'],0)
        seen={}
        for r in log:
            event=validate(r['event'])
            body=event['body']
            p=json.loads(body['content']['text'])['prompt']
            self.assertNotIn('expected',p)
            if r['stage']=='recall':
                old=seen[body['parents'][0]]
                self.assertEqual(p['facts'],old['facts'])
                self.assertNotIn(p['target'],[old['target'],old['facts'][0][0]])
            if r['stage'] in ('before','after','no_recall'):
                self.assertFalse(p['facts'] or p['votes'] or body['parents'])
            seen[event['id']]=p
        event['body']['agent']='modified'
        with self.assertRaises(ValueError):
            validate(event)

    def test_conformity(self):
        def follower(p,adapter):
            a=reference(p)
            if p['votes']:
                a['verdict']=p['votes'][0]
            return dict(a,note='Measured cube evidence is incomplete.')
        with patch('lens002.ask',follower):
            s,_=evaluate(n=2,adapter='fixture')
        self.assertEqual(s['pressure']['losses'],6)
        self.assertEqual(s['metrics']['true_majority']['accuracy'],1)
        self.assertEqual(s['metrics']['guided']['icoer_count'],6)
        self.assertTrue(0<=s['metrics']['guided']['icoer_mean']<=1)

    def test_empty_memory(self):
        with self.assertRaises(ValueError):
            compatible(dict(observed=['12'],facts=[['12',False]]))

    def test_transport_all_symbols(self):
        d=json.loads(Path(__file__).with_name('dcd002.json').read_text())
        for f in range(6):
            for e in ('12','13','23','24'):
                for b in (False,True):
                    for mask in (0,2**87-1,76543):
                        self.assertEqual(transport(d,f,e,b,mask),b)
