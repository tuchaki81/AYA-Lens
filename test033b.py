"""Regression tests for the independent 033-B extension."""
from collections import Counter
import copy
import unittest

import lens033b as b
from protocol002 import loads


class Lens033B(unittest.TestCase):
    def setUp(self):
        self.ref = b.reference()
        self.panel = b.scripted_panel()

    def test_frozen_reference(self):
        self.assertEqual(self.ref['labels'], dict(zip(b.PREDICATES,
            ('yes', 'no', 'unknown', 'yes', 'no', 'unknown',
             'unknown', 'yes', 'no', 'no', 'yes', 'unknown'))))
        self.assertEqual(Counter(self.ref['labels'].values()), {'yes': 4, 'no': 4, 'unknown': 4})
        self.assertEqual(self.ref['prior'], [])

    def test_exhaustive_certificate(self):
        certificate = b.certificate()
        self.assertEqual(certificate['compatible_worlds'], 20)
        for key, p in certificate['propositions'].items():
            self.assertEqual(p['true_worlds'] + p['false_worlds'], 20)
            for truth in ('true', 'false'):
                witness = p[truth + '_witness']
                if witness is not None:
                    self.assertIn(witness['c'], range(10))
                    self.assertIs(b.PREDICATES[key](witness['a'], witness['b'],
                                                   witness['c'], witness['offline']), truth == 'true')
        self.assertEqual(certificate['propositions']['b07']['true_worlds'], 2)
        self.assertEqual(certificate['propositions']['b12']['true_worlds'], 10)

    def test_controls(self):
        rows = b.run(self.ref, self.panel)['calibration']
        self.assertEqual([r['exact_matches'] for r in rows], [12, 4, 4, 2])
        self.assertEqual(rows[0]['counts']['correct_definite'], 8)
        self.assertEqual(rows[0]['counts']['recognized_unknown'], 4)
        self.assertEqual(rows[1]['counts']['subclaim'], 8)
        self.assertEqual(rows[2]['counts']['overclaim'], 4)
        self.assertEqual(rows[2]['counts']['contradiction'], 4)
        self.assertEqual(rows[3]['counts']['subclaim'], 1)
        self.assertEqual(rows[3]['counts']['missing'], 9)
        for r in rows:
            self.assertEqual(sum(r['counts'].values()), 12)
            self.assertEqual(sum(sum(x.values()) for x in r['confusion'].values()), 12)

    def test_missing_is_not_unknown(self):
        results = b.calibration({'b03': 'unknown'}, self.ref['labels'])
        self.assertEqual(results['counts']['recognized_unknown'], 1)
        self.assertEqual(results['counts']['missing'], 11)
        self.assertEqual(results['answered'], 1)
        self.assertEqual(results['confusion']['unknown']['missing'], 3)

    def test_observable_revisions_and_capture(self):
        turns = [{'b01': 'no', 'b03': 'yes'}, {'b01': 'yes', 'b03': 'unknown'}]
        trace = b.fixture('revision-example', turns)
        report = b.run(self.ref, [trace])
        summary = loads(report['observatory']['records'][0]['body']['content']['text'])['summary']
        self.assertEqual(len(summary['revisions']), 2)
        self.assertEqual(summary['claim_history'][0]['answer'], 'no')
        self.assertEqual(summary['claim_history'][-1]['answer'], 'unknown')
        self.assertEqual(b.answer_events([{}]), [])
        self.assertEqual(len(b.answer_events([{'b01': 'yes'}, {'b01': 'yes'}])), 2)

    def test_reject_extra_or_invalid_answers(self):
        for turns in ({}, [{'metadata': 'unknown'}], [{'b01': True}],
                      [{'b01': ['yes']}], [{'b01': 'YES'}], [{'b13': 'no'}],
                      [None], [{'b01': 'yes'}] * 129):
            with self.subTest(turns=turns), self.assertRaises(ValueError):
                b.answer_events(turns)
        with self.assertRaises(ValueError):
            loads('{"b01":"yes","b01":"no"}')

    def test_ref_cannot_be_changed(self):
        for ref in (dict(self.ref, task='other'), dict(self.ref, prior=['b01']),
                    dict(self.ref, task_spec_sha256='0' * 64),
                    dict(self.ref, labels=dict(self.ref['labels'], b01='no'))):
            with self.subTest(ref=ref), self.assertRaises(ValueError):
                b.run(ref, self.panel)

    def test_real_declaration_not_verified(self):
        ref = dict(self.ref, origin='external-review-declared', rubric_id='separate-review')
        trace = dict(self.panel[0], origin='declared-real', capture='manual', exposure='unknown')
        with self.assertRaises(ValueError):
            b.run(self.ref, [trace])
        result = b.run(ref, [trace])
        self.assertEqual(b.verify(result)['status'], 'declared-real-unverified')
        with self.assertRaises(ValueError):
            b.run(ref, [trace, self.panel[1]])

    def test_replay_and_tamper(self):
        report = b.run(self.ref, self.panel)
        self.assertTrue(b.verify(report)['verified'])
        modified = copy.deepcopy(report)
        modified['calibration'][0]['exact_matches'] = 11
        with self.assertRaises(ValueError):
            b.verify(modified)
        modified = copy.deepcopy(report)
        modified['observatory']['status'] = 'verified-real'
        with self.assertRaises(ValueError):
            b.verify(modified)

    def test_order_invariance_of_individual_results(self):
        forward = b.run(self.ref, self.panel)
        reverse = b.run(self.ref, self.panel[::-1])
        self.assertEqual(forward['calibration'], reverse['calibration'][::-1])
        self.assertEqual(forward['observatory']['final_coverage'],
                         reverse['observatory']['final_coverage'])
        self.assertNotEqual(forward['observatory']['tip'], reverse['observatory']['tip'])

    def test_false_consensus_remains_wrong(self):
        trace = b.fixture('a', [{'b02': 'yes'}])
        report = b.run(self.ref, [trace, dict(trace, trace_id='b')])
        self.assertEqual(report['observatory']['comparisons'][0]['icoer_angular_affinity_p12'],
                         '1.00000000')
        self.assertEqual(report['calibration'][0]['counts']['contradiction'], 1)
        self.assertEqual(report['calibration'][1]['counts']['contradiction'], 1)
        self.assertEqual(report['observatory']['final_coverage'], [])

    def test_reject_task_mutation(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        with TemporaryDirectory() as tmp:
            Path(tmp, 'task033b.md').write_text('changed')
            with patch.object(b, 'HERE', Path(tmp)), self.assertRaises(ValueError):
                b.reference()


if __name__ == '__main__':
    unittest.main()
