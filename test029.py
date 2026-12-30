import copy
import json
import unittest
from unittest.mock import patch

import lens029 as l
from protocol002 import validate


class Observer(unittest.TestCase):
    def setUp(self):
        self.data = l.mirror.read(l.HERE/'passage029.json')
        self.event = l.mirror.read(l.HERE/'visit026.json')

    def test_private(self):
        with patch.object(l,'urlopen',side_effect=AssertionError):
            trace = l.lens026.visit(self.event)
            private = validate(l.observe(trace))
            self.assertEqual(len(json.loads(private['body']['content']['text'])['steps']),25)
            for obj in (private,trace,dict(self.data,transcript='private')):
                with self.assertRaises(ValueError):
                    l.draft(obj)
            self.assertFalse(l.draft(self.data)['consent'])
            l.ledger([self.data])

    def test_adaptive(self):
        trace = l.lens027.run(self.event,['idea','skip'])
        info = json.loads(l.observe(trace)['body']['content']['text'])
        self.assertEqual(info['steps'][1]['reply'],'skip')
        trace['steps'][1]['query'] = '57'
        with self.assertRaises(ValueError):
            l.observe(trace)

    def test_mirror(self):
        trace = l.mirror.read(l.HERE/'return028.json')
        info = json.loads(l.observe(trace)['body']['content']['text'])
        self.assertEqual(info['compatible'],16)

    def test_exchange(self):
        row = dict(l.draft(self.data),id=7)
        del row['consent']
        self.assertIn('AYA029 ',l.format_issue(row)['body'])
        page = dict(version=1,entries=[row,dict(id=8,body='AYA029 {}'),dict(body='other')])
        inbox = l.collect(page)
        self.assertEqual(inbox['rejected_indices'],[1])
        incoming = l.select(inbox,7)
        with self.assertRaises(ValueError):
            l.select(inbox,8)
        first = l.ledger([incoming])
        self.assertEqual(first,l.mirror.read(l.HERE/'results029.json'))
        self.assertEqual(len(first['compatible']),8)
        self.assertEqual(l.ledger(l.verify(first)+[incoming]),first)

    def test_isolation(self):
        reply = dict(self.data,disagreement='I disagree.')
        note = dict(origin='visitor',path=[29],question='What changed?')
        book = l.ledger([note,self.data,reply])
        self.assertEqual([r['impact']['status'] for r in book['records']],
                         ['reflection','distinguishing','known case'])
        self.assertEqual(len(book['compatible']),8)
        parent = book['baseline']
        for row in book['records']:
            n = validate(row['narraton'])
            self.assertEqual(n['body']['parents'],[parent])
            parent = n['id']
        altered = copy.deepcopy(book)
        altered['records'][1]['impact']['after'] = 1
        with self.assertRaises(ValueError):
            l.verify(altered)

    def test_invalid(self):
        for change in [dict(path=[True]),dict(question='https://example.org'),
                       dict(question='a'*1801),dict(origin='verified'),
                       dict(case=dict(observed=['57'],target='57'))]:
            with self.assertRaises(ValueError):
                l.card(dict(self.data,**change))
