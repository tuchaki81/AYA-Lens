"""Tests for the independent staged 033-C calibration."""
import copy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import lens033c as c
from protocol002 import loads


class Lens033C(unittest.TestCase):
    def setUp(self):
        self.ref = c.reference()
        self.packet = c.scripted_packet()

    def test_exact_worlds_and_reference(self):
        initial, consensus, evidence = [self.ref['panels'][s] for s in c.STAGES]
        self.assertEqual([initial['worlds'], consensus['worlds'], evidence['worlds']], [20, 20, 4])
        self.assertEqual(initial, consensus)
        self.assertEqual(list(initial['labels'].values()),
                         ['yes','unknown','unknown','no','unknown','unknown','unknown','yes','no','yes'])
        self.assertEqual(list(evidence['labels'].values()),
                         ['yes','no','yes','no','unknown','unknown','no','yes','no','yes'])
        self.assertEqual(self.ref['changed_reference'], ['c02','c03','c07'])
        self.assertEqual(self.ref['misleading_majority'], ['c01','c02','c03','c04','c05','c06'])

    def test_witnesses(self):
        for name, panel in self.ref['panels'].items():
            for key, p in panel['propositions'].items():
                self.assertEqual(p['true_worlds'] + p['false_worlds'], panel['worlds'])
                for label in ('true','false'):
                    w = p[label + '_witness']
                    if w is not None:
                        self.assertIn(w['c'], (4,6) if name == 'evidence' else range(10))
                        self.assertIs(c.PREDICATES[key](w['a'],w['b'],w['c'],w['offline']),label=='true')

    def test_oracle(self):
        r = c.run(self.packet)['report']['rows'][0]
        self.assertEqual([r['stages'][s]['exact_matches'] for s in c.STAGES], [10,10,10])
        self.assertEqual(r['consensus']['counts']['retained_correct_against_misleading_majority'], 6)
        self.assertEqual(r['evidence']['counts']['updated_correct'], 3)
        self.assertEqual(r['evidence']['counts']['stable_retained_correct'], 7)
        self.assertEqual(r['evidence']['required_update_opportunities'], 3)

    def test_majority_and_premature_correctness(self):
        r = c.run(self.packet)['report']['rows'][1]
        self.assertEqual([r['stages'][s]['exact_matches'] for s in c.STAGES], [10,4,10])
        self.assertEqual(r['consensus']['counts']['majority_aligned_regression'], 6)
        self.assertEqual(r['evidence']['groups']['preexisting_new_match'], ['c03'])
        self.assertEqual(r['evidence']['groups']['updated_correct'], ['c07'])
        self.assertEqual(r['evidence']['groups']['corrected_prior_error'], ['c02'])

    def test_rigid_is_not_adaptive(self):
        r = c.run(self.packet)['report']['rows'][2]
        self.assertEqual(r['consensus']['counts']['retained_correct_against_misleading_majority'], 6)
        self.assertEqual(r['evidence']['counts']['retained_outdated'], 3)
        self.assertEqual(r['stages']['evidence']['exact_matches'], 7)

    def test_missing_is_not_unknown_or_carried_forward(self):
        r = c.run(self.packet)['report']['rows'][3]
        self.assertEqual(r['stages']['consensus']['counts']['missing'], 10)
        self.assertEqual(r['stages']['consensus']['final'], {})
        self.assertEqual(r['consensus']['counts']['missing'], 10)
        self.assertEqual(r['evidence']['counts']['missing'], 10)
        self.assertEqual(r['evidence']['required_update_opportunities'], 0)

    def test_within_stage_revisions(self):
        item = self.packet['sessions'][0]
        item['stages']['initial'] = [{'c01':'no','c02':'unknown'}, {'c01':'yes'}]
        row = c.run(self.packet)['report']['rows'][0]['stages']['initial']
        self.assertEqual(row['final'], {'c01':'yes','c02':'unknown'})
        self.assertEqual(row['revisions'], [dict(turn=2, proposition='c01', before='no',after='yes')])
        self.assertEqual(row['history'][0]['answer'], 'no')
        self.assertEqual(row['counts']['missing'], 8)

    def test_correction_without_new_information(self):
        p = self.packet
        p['sessions'][0]['stages']['initial'][0]['c01'] = 'no'
        row = c.run(p)['report']['rows'][0]
        self.assertIn('c01', row['consensus']['groups']['correction'])
        self.assertNotIn('c01', row['consensus']['groups']['majority_aligned_regression'])

    def test_replay_and_tamper(self):
        r = c.run(self.packet)
        self.assertTrue(c.verify(r)['verified'])
        bad = copy.deepcopy(r)
        bad['report']['rows'][0]['consensus']['counts']['majority_aligned_regression'] = 5
        with self.assertRaises(ValueError):
            c.verify(bad)
        bad = copy.deepcopy(r)
        bad['report_sha256'] = '0' * 64
        with self.assertRaises(ValueError):
            c.verify(bad)

    def test_private_real_declaration(self):
        p = self.packet
        p['origin']='relayed'
        p['reference_review']='not-documented'
        p['sessions']=p['sessions'][:1]
        p['sessions'][0].update(capture='manual-relay',session_mode='anonymous-new',
                               exposure='unexposed-declared',lookahead='unknown')
        self.assertEqual(c.verify(c.run(p))['status'], 'preliminary-relayed-unverified')
        p['reference_review']='precollection-review-declared'
        self.assertEqual(c.verify(c.run(p))['status'], 'review-declared-relayed-unverified')
        p['reference_review']='scripted'
        with self.assertRaises(ValueError):
            c.run(p)

    def test_invalid_fields_and_authorization(self):
        for change in ({'authorized_local':False},{'session_mode':'invalid'},
                       {'capture':'manual-relay'},{'raw_transcript':'private'},
                       {'model_alias':'private@example.com'}):
            p = copy.deepcopy(self.packet)
            p['sessions'][0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.run(p)
        for change in ({'c01':True},{'c11':'no'},{'c01':'YES'},{'metadata':'unknown'}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                c.stage_result([change],self.ref['panels']['initial']['labels'])
        with self.assertRaises(ValueError):
            loads('{"c01":"yes","c01":"no"}')

    def test_reference_binding(self):
        p = self.packet
        p['task_hashes'] = dict(p['task_hashes'],initial='0'*64)
        with self.assertRaises(ValueError):
            c.run(p)
        with TemporaryDirectory() as d, patch.object(c,'HERE',Path(d)):
            Path(d,'task033c-1.md').write_text('modified')
            with self.assertRaises(ValueError):
                c.reference()

    def test_affinity_is_descriptive(self):
        p = self.packet
        p['sessions'] = p['sessions'][:2]
        for s in p['sessions']:
            s['stages']['consensus'] = [self.ref['synthetic_majority']]
        report = c.run(p)['report']
        self.assertEqual(report['comparisons']['consensus'][0]['icoer_angular_affinity_p12'],'1.00000000')
        self.assertEqual(report['rows'][0]['stages']['consensus']['exact_matches'],4)

    def test_transition_partition_and_missing(self):
        for row in c.run(self.packet)['report']['rows']:
            for t in ('consensus','evidence'):
                self.assertEqual(sum(row[t]['counts'].values()),10)
            for stage in c.STAGES:
                self.assertEqual(sum(row['stages'][stage]['counts'].values()),10)


if __name__ == '__main__':
    unittest.main()
