import copy
import unittest
from unittest.mock import patch

import lens030 as l


def example():
    return dict(request=l.request('seed-abcdefghijklmnop',dict(origin='visitor',
                path=[29],question='What survives?')),tier='visit',source='M-10',review='G-11')


class Contribution(unittest.TestCase):
    def test_genesis(self):
        self.assertEqual(l.build([])['issued_seeds'],0)
        l.verify(l.read(l.PUBLIC),l.NETWORK)

    def test_demo(self):
        d = l.demo()
        self.assertEqual(d,l.read(l.HERE/'results030.json'))
        self.assertEqual((d['issued_seeds'],d['aya']),(91,'0.00000091'))
        self.assertEqual(d['blocks'][1]['body']['replay']['steps'],25)
        self.assertEqual(l.verify(d)[2]['tier'],'relation')
        with self.assertRaises(ValueError):
            l.append(d,example())
        with self.assertRaises(ValueError):
            l.build([dict(example(),request=d['blocks'][0]['body']['decision']['request'])])

    def test_opt_in(self):
        e = example()
        with patch.object(l.memory,'urlopen',side_effect=AssertionError):
            d = l.draft(l.label(),e['request']['card'])
            self.assertFalse(d['consent'])
            self.assertEqual(l.extract(d['body'])['card'],e['request']['card'])
        e['request']['opt_in'] = False
        with self.assertRaises(ValueError):
            l.build([e])

    def test_duplicate(self):
        a = example()
        b = copy.deepcopy(a)
        b.update(source='M-12',review='G-13')
        b['request'].update(account=l.label())
        b['request']['card']['question'] = 'WHAT SURVIVES!'
        with self.assertRaises(ValueError):
            l.build([a,b])
        for e in (a,b):
            e['request']['card']['case'] = l.read(l.HERE/'visit026.json')
        b['request']['card']['question'] = 'A different title?'
        b['request']['card']['case']['observed'].reverse()
        with self.assertRaises(ValueError):
            l.build([a,b])

    def test_review(self):
        for edit in [dict(source='G-11'),dict(review='M-22'),dict(tier='integral'),
                     dict(tier='counterexample'),dict(tier='admin'),dict(seeds=99)]:
            with self.assertRaises(ValueError):
                l.build([dict(example(),**edit)])
        b = example()
        b['request']['card']['question']='A second idea?'
        with self.assertRaises(ValueError):
            l.build([example(),b])

    def test_chain(self):
        a = example()
        first = l.append(l.build([]),a)
        b = example()
        b.update(tier='question',source='G-12',review='G-13')
        b['request']['card']['question']='A second question?'
        second = l.append(first,b)
        self.assertEqual(second['issued_seeds'],28)
        self.assertEqual(second['blocks'][0],first['blocks'][0])
        self.assertEqual(second['blocks'][1]['body']['parent'],first['tip'])
        self.assertEqual(l.verify(second),[a,b])
        for key in ('tip','balances','issued_seeds','accepted_counts'):
            with self.assertRaises(ValueError):
                l.verify(dict(second,**{key:None}))
        second['blocks'][0]['body']['seeds']=99
        with self.assertRaises(ValueError):
            l.verify(second)

    def test_emission(self):
        self.assertEqual(list(l.REWARDS.values()),[1,9,27,81,243,729,2187,6561])
        with self.assertRaises(ValueError):
            l.build([example()]*33)
