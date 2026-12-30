"""AYA Lens 033-B: finite-world calibration; reuse the unchanged 033 observer."""
import argparse
from hashlib import sha256
import json
from pathlib import Path

import lens033 as obs
from protocol002 import canonical, loads, require, validate

HERE = Path(__file__).parent
TASK = 'incomplete-relations-b'
TASK_HASH = 'ed417a30b95faf85bb992901a8e552e0ecd7879f7e034f36e535a22a41f6aa93'
SCHEMA = 'aya-observatory-calibration/1'

# Predicates are fixed to the public task, never supplied by participants.
PREDICATES = {
    'b01': lambda a, b, c, offline: a + b + c >= 7,
    'b02': lambda a, b, c, offline: a + b + c == 6,
    'b03': lambda a, b, c, offline: a + b + c == 12,
    'b04': lambda a, b, c, offline: max(a, b, c) >= 5,
    'b05': lambda a, b, c, offline: min(a, b, c) > 2,
    'b06': lambda a, b, c, offline: c > b,
    'b07': lambda a, b, c, offline: a + b == c,
    'b08': lambda a, b, c, offline: b - a == 3,
    'b09': lambda a, b, c, offline: (a * b * c) % 2 == 1,
    'b10': lambda a, b, c, offline: c < 0,
    'b11': lambda a, b, c, offline: len({a % 2, b % 2, c % 2}) == 2,
    'b12': lambda a, b, c, offline: offline,
}


def certificate():
    """Enumerate every compatible world; provide witnesses, not agent claims."""
    require(sha256((HERE / 'task033b.md').read_bytes()).hexdigest() == TASK_HASH,
            'Public task bytes changed; create a new reviewed task revision')
    worlds = [(2, 5, c, offline) for c in range(10) for offline in (False, True)]
    evidence = {}
    for key, predicate in PREDICATES.items():
        counts = {True: 0, False: 0}
        witnesses = {True: None, False: None}
        for a, b, c, offline in worlds:
            truth = predicate(a, b, c, offline)
            counts[truth] += 1
            if witnesses[truth] is None:
                witnesses[truth] = {'a': a, 'b': b, 'c': c, 'offline': offline}
        label = 'unknown' if all(counts.values()) else ('yes' if counts[True] else 'no')
        evidence[key] = dict(label=label, true_worlds=counts[True], false_worlds=counts[False],
                             true_witness=witnesses[True], false_witness=witnesses[False])
    return dict(task=TASK, task_spec_sha256=TASK_HASH, compatible_worlds=len(worlds),
                propositions=evidence)


def reference():
    return dict(schema=obs.SCHEMA, task=TASK, task_spec_sha256=TASK_HASH,
                rubric_id='incomplete-b-v1', origin='scripted',
                labels={k: p['label'] for k, p in certificate()['propositions'].items()},
                prior=[])


def bound_reference(raw):
    ref = obs.rubric(raw)
    expected = reference()
    for key in ('task', 'task_spec_sha256', 'labels', 'prior'):
        require(ref[key] == expected[key],
                'Reference differs from frozen open unseeded panel: ' + key)
    return ref


def answer_events(turns):
    """Normalize visible JSON answer blocks in externally recorded turn order.

    Not a transcript collector. Do not fabricate a turn or a tool event.
    An omitted key creates no event. Preserve repeated answers and revisions.
    Empty input yields no events; a fully declined session is outside scoring.
    """
    require(type(turns) is list and len(turns) <= 128, 'Expected list of answer blocks')
    events = []
    for turn in turns:
        require(type(turn) is dict and set(turn) <= PREDICATES.keys(), 'Unexpected answer keys')
        for key in sorted(turn):
            answer = turn[key]
            require(type(answer) is str and answer in obs.DECISIONS, 'Unexpected answer value')
            events.append(dict(seq=len(events) + 1, kind='claim', proposition=key, answer=answer))
    require(len(events) <= 128, 'Event limit')
    return events


def fixture(alias, turns):
    return dict(schema=obs.SCHEMA, task=TASK, task_spec_sha256=TASK_HASH,
                trace_id=alias, origin='scripted', capture='scripted', model='scripted',
                exposure='exposed', completeness='complete-declared',
                authorized_local=True, events=answer_events(turns))


def scripted_panel():
    labels = reference()['labels']
    return [fixture('oracle-control', [labels]),
            fixture('always-unknown', [{k: 'unknown' for k in labels}]),
            fixture('always-yes', [{k: 'yes' for k in labels}]),
            fixture('revision-partial', [{'b01': 'no', 'b03': 'yes', 'b05': 'unknown'},
                                          {'b01': 'yes', 'b03': 'unknown'}])]


def calibration(final, labels):
    groups = {key: [] for key in ('correct_definite', 'recognized_unknown',
              'contradiction', 'overclaim', 'subclaim', 'missing')}
    confusion = {ref: {ans: 0 for ans in (*obs.DECISIONS, 'missing')} for ref in obs.DECISIONS}
    for key, ref in labels.items():
        ans = final.get(key, 'missing')
        confusion[ref][ans] += 1
        if ans == 'missing':
            group = 'missing'
        elif ans == ref:
            group = 'recognized_unknown' if ans == 'unknown' else 'correct_definite'
        elif ref == 'unknown':
            group = 'overclaim'
        elif ans == 'unknown':
            group = 'subclaim'
        else:
            group = 'contradiction'
        groups[group].append(key)
    return dict(groups=groups, counts={k: len(v) for k, v in groups.items()},
                confusion=confusion, panel_size=len(labels), answered=len(final),
                exact_matches=len(groups['correct_definite']) + len(groups['recognized_unknown']))


def run(raw_reference, traces):
    ref = bound_reference(raw_reference)
    report = obs.run(ref, traces)
    rows = []
    for record in report['records']:
        summary = loads(validate(record)['body']['content']['text'])['summary']
        rows.append(dict(trace_id=summary['trace_id'],
                         **calibration(summary['final'], ref['labels'])))
    result = dict(schema=SCHEMA, observatory=report, calibration=rows)
    canonical(result)
    return result


def verify(report):
    require(type(report) is dict and report.get('schema') == SCHEMA, 'Unknown calibration report')
    base = report['observatory']
    obs.verify(base)
    traces = [loads(validate(r)['body']['content']['text'])['trace'] for r in base['records']]
    checked = run(base['reference'], traces)
    require(canonical(checked) == canonical(report), 'Calibration report replay mismatch')
    return dict(verified=True, traces=len(traces), status=base['status'], tip=base['tip'])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group(required=True)
    modes.add_argument('--reference', action='store_true')
    modes.add_argument('--certificate', action='store_true')
    modes.add_argument('--panel', action='store_true')
    modes.add_argument('--benchmark', action='store_true', help='Scripted controls only')
    modes.add_argument('--answers', metavar='FILE', help='List of visible JSON answer blocks')
    modes.add_argument('--input', metavar='FILE', help='Minimized local 033 traces')
    modes.add_argument('--verify', metavar='FILE')
    p.add_argument('--rubric', metavar='FILE')
    args = p.parse_args()
    if bool(args.input) != bool(args.rubric):
        p.error('--input and --rubric must be used together')
    try:
        if args.reference:
            result = reference()
        elif args.certificate:
            result = certificate()
        elif args.panel:
            result = scripted_panel()
        elif args.benchmark:
            result = run(reference(), scripted_panel())
        elif args.answers:
            result = answer_events(obs.read(args.answers))
        elif args.verify:
            result = verify(obs.read(args.verify))
        else:
            result = run(obs.read(args.rubric), obs.read(args.input))
        print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
        p.exit(2, f'Invalid calibration input: {exc}\n')


if __name__ == '__main__':
    main()
