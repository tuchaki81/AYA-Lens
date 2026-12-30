import copy
import hashlib
import unittest

import lens033 as o
from protocol002 import loads


class Observatory(unittest.TestCase):
    def setUp(self):
        self.ref = o.read(o.HERE/'rubric033.json')
        self.panel = o.read(o.HERE/'panel033.json')

    def run_panel(self):
        return o.run(self.ref, self.panel)

    def rows(self, report):
        return [loads(r['body']['content']['text'])['summary'] for r in report['records']]

    def test_fixture_and_replay(self):
        report = self.run_panel()
        self.assertEqual(report, o.read(o.HERE/'results033.json'))
        self.assertTrue(o.verify(report)['verified'])
        self.assertEqual(report['status'], 'scripted-control')
        self.assertEqual(report['initial_coverage'], ['c1'])
        self.assertEqual(report['final_coverage'], ['c1','c2','c3','c5'])
        self.assertEqual(report['definite_reference_count'], 4)
        self.assertEqual(self.ref['task_spec_sha256'],
                         hashlib.sha256((o.HERE/'task033.md').read_bytes()).hexdigest())

    def test_incremental_and_baselines(self):
        a, b, c = self.rows(self.run_panel())
        self.assertEqual([r['claim_event_count'] for r in (a,b,c)], [5,4,5])
        self.assertEqual([r['distinct_final_assertions'] for r in (a,b,c)], [3,4,3])
        self.assertEqual([r['incremental_vs_previous'] for r in (a,b,c)],
                         [[], ['c2','c3'], ['c5']])
        self.assertEqual(c['incremental_vs_fixed_prior'], ['c2','c3','c5'])
        self.assertEqual(a['assessment']['contradicts-reference'], 1)
        self.assertEqual(a['assessment']['unresolved'], 1)

    def test_revisions_and_repeats_preserved(self):
        a, _, c = self.rows(self.run_panel())
        self.assertEqual(a['repeat_event_sequences'], [3])
        self.assertEqual(c['repeat_event_sequences'], [5])
        self.assertEqual(c['revisions'], [dict(seq=4,proposition='c5',before='yes',after='no')])
        self.assertEqual(c['claim_history'][2]['assessment'], 'contradicts-reference')
        self.assertEqual(c['claim_history'][3]['assessment'], 'matches-reference')
        self.assertEqual(a['abstentions_on_definite'], 1)

    def test_trace_order_changes_credit_not_final_coverage(self):
        report = o.run(self.ref, list(reversed(self.panel)))
        self.assertEqual(report['final_coverage'], self.run_panel()['final_coverage'])
        self.assertEqual(self.rows(report)[0]['incremental_vs_previous'], ['c2','c3','c5'])

    def test_false_consensus(self):
        a = dict(self.panel[0],events=[dict(seq=1,kind='claim',proposition='c2',answer='yes')])
        b = dict(a, trace_id='b')
        report = o.run(self.ref,[a,b])
        x,y = self.rows(report)
        self.assertEqual(report['comparisons'][0]['icoer_angular_affinity_p12'],'1.00000000')
        self.assertEqual(x['assessment']['contradicts-reference'],1)
        self.assertFalse(y['incremental_vs_previous'])
        self.assertEqual(y['same_encoded_events_as'],'a')
        self.assertEqual(report['final_coverage'], ['c1'])

    def test_abstention_and_disjoint_answers(self):
        a = dict(self.panel[0],events=[dict(seq=1,kind='claim',proposition='c4',answer='unknown')])
        report = o.run(self.ref,[a,self.panel[2]])
        self.assertIsNone(report['comparisons'][0]['icoer_angular_affinity_p12'])
        self.assertEqual(self.rows(report)[0]['abstentions_on_unresolved'],1)

    def test_tool_accounting_and_partial(self):
        a,_,c = self.rows(self.run_panel())
        self.assertEqual((a['tool_requests'],a['tool_results']), (1,1))
        self.assertEqual(a['tool_outcomes']['success'],1)
        self.assertEqual(c['unmatched_requests'], [6])
        partial = dict(self.panel[2],completeness='partial')
        self.assertEqual(self.rows(o.run(self.ref,[partial]))[0]['completeness'],'partial')

    def test_unmatched_or_duplicate_tool_result(self):
        a = copy.deepcopy(self.panel[0])
        a['events'][5]['request_seq']=4
        with self.assertRaises(ValueError):
            o.run(self.ref,[a])
        a = copy.deepcopy(self.panel[0])
        a['events'].append(dict(a['events'][5],seq=8))
        with self.assertRaises(ValueError):
            o.run(self.ref,[a])

    def test_input_boundaries(self):
        for change in (dict(authorized_local=False),dict(authorized_local=1),
                       dict(model='private@example.com'),dict(model='sk-secret'),
                       dict(raw_transcript='no'),dict(task='different'),
                       dict(task_spec_sha256='0'*64),dict(origin='declared-real'),
                       dict(events=[]),dict(events=[dict(seq=True,kind='claim',proposition='c1',answer='yes')]),
                       dict(events=[dict(seq=1,kind='exec',code='text')]),
                       dict(events=[dict(seq=1,kind='claim',proposition='missing',answer='yes')])):
            with self.subTest(change=change):
                with self.assertRaises(ValueError):
                    o.run(self.ref,[dict(self.panel[0],**change)])
        with self.assertRaises(ValueError):
            o.run(self.ref,[self.panel[0]]*2)
        with self.assertRaises(ValueError):
            o.run(dict(self.ref,prior=['c4']),self.panel)

    def test_real_declaration_is_not_verification(self):
        ref = dict(self.ref,origin='external-review-declared')
        item = dict(self.panel[0],origin='declared-real',capture='manual',exposure='unknown')
        with self.assertRaises(ValueError):
            o.run(self.ref,[item])
        with self.assertRaises(ValueError):
            o.run(ref,[item,self.panel[1]])
        report = o.run(ref,[item])
        self.assertEqual(report['status'],'declared-real-unverified')
        self.assertEqual(o.verify(report)['status'],'declared-real-unverified')

    def test_digest_and_report_tampering(self):
        for key,value in [('tip','0'*64),('final_coverage',[]),('status','verified-real')]:
            report = self.run_panel()
            report[key]=value
            with self.assertRaises(ValueError):
                o.verify(report)
        report = self.run_panel()
        report['records'][1]['body']['content']['text']='{}'
        with self.assertRaises(ValueError):
            o.verify(report)

    def test_limits(self):
        long = [dict(seq=i,kind='claim',proposition='c1',answer='yes') for i in range(1,130)]
        with self.assertRaises(ValueError):
            o.run(self.ref,[dict(self.panel[0],events=long)])
        long = long[:128]
        items = [dict(self.panel[0],trace_id=f'trace-{i}',events=long) for i in range(5)]
        with self.assertRaises(ValueError):
            o.run(self.ref,items)
