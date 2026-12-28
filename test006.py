import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch
import lens006 as l
from publicar006 import generate, SEEDS

def dummy(p):
    return dict(verdict='unknown',confidence=.7)

class Lens006(unittest.TestCase):
    def test_transfer_and_balance(self):
        for s in SEEDS:
            for side in 'AB':
                rows=l.build(s,side)
                def specs(block):
                    return sorted((x['answer'],len(l.family(set(x['observed'])))) for x in block)
                self.assertEqual(specs(rows[:3]),specs(rows[-3:]))
                self.assertEqual(len({tuple(x['observed']) for x in rows[:3]+rows[-3:]}),6)
                self.assertEqual(sum(x['answer']=='yes' for x in rows[3:11]),4)
                self.assertEqual(rows[11]['answer'],'unknown')

    def test_context_control(self):
        seen=[]
        def check(q):
            self.assertNotIn('answer',str(q))
            self.assertNotIn('support',q)
            self.assertEqual(len(q['history']),len(seen))
            seen.append(q)
            return dummy(q)
        r=l.run(SEEDS[0],'A',check,range(2,10),context=True)
        self.assertEqual(len(seen),16)
        self.assertEqual(r['delta'],0)
        self.assertFalse(r['memory']['changed'])
        self.assertIsNone(r['memory']['received'])
        self.assertAlmostEqual(r['rows'][11]['brier'],.09)
        self.assertEqual(r['stages']['1']['underclaim'],2)
        self.assertFalse(l.run(SEEDS[1],'A',dummy,previous=r)['return_visit']['repeated'])

    def test_voluntary(self):
        for s in SEEDS:
            for j,side in enumerate('AB'):
                p=l.pair(s)
                o,t=p[j]
                e=next(e for e in p[1-j][0] if l.truth(o+[e],t)!='unknown')
                result=l.run(s,side,dummy,inbox=e)
                self.assertTrue(result['memory']['discriminating'])
                self.assertEqual(result['memory']['delta'],-1)
                self.assertEqual(len(result['memory']['trace']),6)
                self.assertIsNone(l.receive(s,side,e,[7])[0])
        with self.assertRaises(ValueError):
            l.receive(s,'A','36')

    def test_technical(self):
        audit=l.audit(SEEDS[0],'A')
        self.assertEqual(len(audit['transport']),16)
        self.assertEqual(audit['transport']['0']['delivered'],7)
        self.assertEqual(len(audit['dcd']),6)
        self.assertEqual(audit['geometry']['points'],62)

    def test_invalid(self):
        with patch('builtins.input',return_value='{"verdict":"yes","confidence":2}'):
            with self.assertRaises(ValueError):
                l.external('manual',{})

    def test_published(self):
        with tempfile.TemporaryDirectory() as d:
            generate(d)
            self.assertEqual(len(list(Path(d).glob('*.md'))),9)
            for f in Path(d).glob('*.md'):
                self.assertEqual(f.read_bytes(),Path(__file__).with_name(f.name).read_bytes())
                if f.name.startswith('006'):
                    self.assertEqual(f.read_text(encoding='utf8').count('Apoio ·'),0 if 'controle' in f.name else 8)
