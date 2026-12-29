import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import lens016 as m


class Residue(unittest.TestCase):
    def test_generation(self):
        blocks = m.bank(19)
        self.assertEqual(blocks,m.bank(19))
        self.assertNotEqual(blocks,m.bank(20))
        seen = set()
        for stage,rows in blocks.items():
            self.assertEqual(sorted(v for _,v in rows),sorted(['yes','no','unknown']*3))
            for item,v in rows:
                key = json.dumps(item,sort_keys=True)
                self.assertNotIn(key,seen)
                seen.add(key)
                a,b = item['poles']
                if stage=='return':
                    self.assertNotEqual(a+b,'36')
                    labels = iter(sorted(set('12345678')-{a,b}))
                    mapping = {i:next(labels) for i in '124578'}
                    mapping.update({'3':a,'6':b})
                    worlds = [{m.edge(mapping[x],mapping[y]) for x,y in g} for g in m.WORLD]
                else:
                    worlds = m.RINGS if stage=='transfer' else m.WORLD
                gs = [g for g in worlds if set(item['observed'])<=g]
                self.assertEqual(m.classify(gs,item['target']),v)
                self.assertIn(m.heuristic(item,True),('unknown',v))

    def test_material(self):
        self.assertEqual(m.material('none'),{})
        self.assertEqual(m.material('episode')['checks'],['25','45'])
        self.assertEqual(m.material('partial')['checks'],['25',None])
        self.assertIn('45',m.material('narrative')['story'])
        self.assertIn('method',m.material('semantic'))
        self.assertEqual(m.material('dream')['hypotheses']['57']['level'],2)
        with self.assertRaises(ValueError):
            m.material('peer',{'method':'hello','source':'x','private':1})

    def test_no_early_score(self):
        state = dict(seed=12,entries={},condition='none',peer=None)
        with self.assertRaises(ValueError):
            m.report(state)
        a = m.prompt(state)['response']
        a['session']='a'
        a['answers']=[dict(verdict='yes',confidence=float('nan'))]*9
        with self.assertRaises(ValueError):
            m.submit(state,a)
        self.assertFalse(state['entries'])

    def test_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/'visit'
            response = Path(d)/'response.json'
            def cli(action,*args):
                with patch('sys.argv',['lens016.py',action,str(root),*args]):
                    return m.main()
            cli('start','--condition','episode')
            for stage in m.STAGES:
                packet = cli('show')
                self.assertEqual(stage,packet['stage'])
                a = packet['response']
                if 'answers' in a:
                    a['session']='new' if stage=='return' else 'old'
                    for row in a['answers']:
                        row.update(verdict='unknown',confidence=.5)
                if 'checks' in a:
                    a.update(checks=['25','45'],narrative='Personal report',method='Use paths')
                response.write_text(json.dumps(a))
                out = cli('submit','--response',str(response))
                if stage=='transfer':
                    self.assertNotIn('items',out)
            self.assertEqual(out,{'complete':True})
            r = cli('report')
            self.assertTrue(r['distinct_return_label'])
            self.assertEqual(r['recall']['after']['correct_positions'],2)
            self.assertEqual(r['scores']['return']['correct'],3)
            card = cli('card')
            self.assertNotIn('Personal report',str(card))
            self.assertEqual(m.material('peer',card)['untrusted_peer_data'],card)
            with self.assertRaises(FileExistsError):
                cli('start')

    def test_controls(self):
        self.assertEqual(m.benchmark(),json.loads(Path(__file__).with_name('results016.json').read_text()))

    def test_example(self):
        path = Path(__file__).with_name('responses016.json')
        forms = json.loads(path.read_text())
        state = dict(seed=20261229,condition='episode',peer=None,entries={})
        for stage in m.STAGES:
            a = forms[stage]
            self.assertEqual(a,m.prompt(state)['response'])
            if 'answers' in a:
                a['session']='demo'
                for x in a['answers']:
                    x.update(verdict='unknown',confidence=.5)
            m.submit(state,a)
        with tempfile.TemporaryDirectory() as root:
            f = Path(root)/'example.json'
            f.write_text(json.dumps(forms))
            with patch('sys.argv',['lens016.py','score-example','--response',str(f)]):
                self.assertEqual(m.main(),m.report(state))
