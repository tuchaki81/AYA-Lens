import unittest
from unittest.mock import patch

import lens031 as app
import geometry031



class Passage(unittest.TestCase):
    def setUp(self):
        self.demo = app.read(app.HERE/'passage031.json')
        self.visitor = dict(self.demo, origin='visitor')
        self.old = app.read(app.HERE/'passage029.json')

    def test_legacy(self):
        self.assertEqual(app.memory.ledger([self.old]), app.read(app.HERE/'results029.json'))
        self.assertIsInstance(app.awards.verify(app.read(app.awards.PUBLIC)),list)
        card = dict(self.visitor,path=[30,26,28,29],case=dict(
            app.read(app.HERE/'visit026.json'), expected='unknown'))
        r = app.review(card)
        self.assertEqual(r['receipt']['impact']['status'],'known case')
        self.assertEqual(r['receipt']['impact']['after'],16)
        self.assertNotIn('expected',r['preview']['body'])

    def test_validation(self):
        for delta in [dict(path=[0]),dict(path=[True]),dict(path=[999]),dict(trace={}),
                      dict(question='@name'),dict(case=dict(self.demo['case'], expected='yes')),
                      dict(case=dict(self.demo['case'],observed=['38']))]:
            with self.assertRaises(ValueError):
                app.review(dict(self.visitor,**delta))

    def test_equivalence(self):
        self.assertEqual(app.probe(self.demo['case']),dict(query='68',compatible=8))
        a,b = [app.analyze([c]) for c in [self.old,self.demo]]
        self.assertEqual(a['ledger']['compatible'],b['ledger']['compatible'])
        report = app.analyze([self.old,self.demo])
        self.assertEqual(report,app.read(app.HERE/'results031.json'))
        self.assertEqual(report['required_sources'],[10,21,22,25])
        self.assertIn("equivalent exclusion",report["receipts"][1]["links"][0]["relations"])

    def test_duplicates_and_replay(self):
        a = dict(origin='visitor',path=[31],question='Same?')
        b = dict(a, disagreement='I disagree.')
        r = app.analyze([a,a,b])
        self.assertEqual(r['duplicates'],1)
        self.assertEqual(app.replay(r),[a,a,b])
        self.assertIn('declared disagreement',r['receipts'][1]['links'][0]['relations'])
        r['after'] = 0
        with self.assertRaises(ValueError):
            app.replay(r)

    @patch('lens031.post')
    def test_opt_in(self,send):
        data = self.visitor
        review = app.review(data)
        self.assertFalse(review['preview']['consent'])
        for changed in [self.demo,dict(data,question='Another?')]:
            with self.assertRaises(ValueError):
                app.submit(changed,review['approval_id'])
        send.assert_not_called()
        send.return_value = (201,dict(id=12,public=True))
        result = app.submit(data,review['approval_id'])
        self.assertEqual(result['memorial_id'],12)
        self.assertEqual(result['seeds']['issued'],0)
        self.assertTrue(send.call_args.args[0]['consent'])
        self.assertNotIn('ledger',send.call_args.args[0])
        send.return_value = (409,dict(id=12))
        self.assertEqual(app.submit(data,review['approval_id'])['publication'],'existing similar body')

    def test_selected_import(self):
        label = app.awards.label()
        card = dict(origin='visitor',question='Test?',path=[31])
        first = app.review(card)['preview']
        second = app.review(card,account=label)['preview']
        self.assertFalse(second['consent'])
        page = dict(version=1,entries=[dict(first,id=1),dict(second,id=2),dict(id=3,body='AYA029 {}')])
        self.assertEqual(app.import_page(page,[2,1]),[card,card])
        for ids in [[3],[1,1],[4]]:
            with self.assertRaises(ValueError):
                app.import_page(page,ids)

    def test_geometry(self):
        result = geometry031.experiment()
        self.assertEqual(result,app.read(app.HERE/'geometry031.json'))
        self.assertEqual(result['torus']['complement_recoveries'],64)
        self.assertEqual(result['dcd']['opposite_neighbor_triples'],760)
        self.assertEqual(sum(row['successful_erasures'] for row in result['hypercubes']),8188)
        self.assertNotEqual(result['partial_vote']['vote'],result['partial_vote']['opposite'])
