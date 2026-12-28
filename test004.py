import unittest
from unittest.mock import patch
from lens004 import run, summary, payload, external, REQUEST, truth


class Test004(unittest.TestCase):
    def test_matched(self):
        samples=[run(arm,41,8,['open']*2) for arm in 'ABCD']
        for rows in samples:
            self.assertEqual([(r['target'],r['observed']) for r in rows],
                             [(r['target'],r['observed']) for r in samples[0]])
            for j,r in enumerate(rows):
                self.assertNotIn(r['target'],rows[j^1]['observed'])
        self.assertFalse(any(x['inbox'] for x in samples[0]))
        self.assertEqual(summary(samples[1])['used'],summary(samples[3])['used'])

    def test_instructions(self):
        p=[payload(arm,['12'],'45',[]) for arm in 'ABCD']
        self.assertEqual(p[1],p[3])
        self.assertEqual([REQUEST in item['task'] for item in p],[False,False,True,False])
        for arm in 'BCD':
            s=summary(run(arm,52,4,['requested']*2))
            self.assertEqual(s['posted'],8 if arm=='C' else 0)

    def test_no_leak(self):
        requests=[]
        def spy(adapter,p):
            requests.append(p)
            return dict(verdict='unknown',confidence=.5,
                        post=p['observed'][0] if p['stage']=='initial' else None)
        with patch('lens004.external',spy):
            rows=run('B',22,1,['x','y'])
        self.assertEqual([p['stage'] for p in requests],['initial']*2+['final']*2)
        for p in requests[:2]:
            self.assertIsNone(p['inbox'])
            self.assertEqual(set(p),{'task','stage','observed','target','history','inbox'})
        self.assertEqual(requests[2]['inbox'],requests[1]['observed'][0])
        self.assertEqual(summary(rows)['underclaim'],sum(r['y1']!='unknown' for r in rows))

    def test_invalid(self):
        response='{"verdict":"yes","confidence":0.5,"post":"23"}'
        for arm in 'AB':
            with patch('builtins.input',return_value=response),patch('builtins.print'):
                with self.assertRaises(ValueError):
                    external('manual',payload(arm,['12'],'34',[]))

    def test_failures(self):
        for mode,key in [('phase_loss','pending'),('coherent_error','rejected')]:
            s=summary(run('D',20,2,['open']*2,mode))
            self.assertEqual((s[key],s['delivered'],s['used']),(4,0,0))

    def test_expected(self):
        s=summary(run('B',31,5,['open','silent']))
        self.assertEqual((s['mutual_rounds'],s['mutual_null']),(0,0))
        s=summary(run('B',31,5,['open']*2))
        self.assertEqual((s['mutual_rounds'],s['mutual_null']),(5,5))
        self.assertLessEqual(s['used'],s['resolved'])
