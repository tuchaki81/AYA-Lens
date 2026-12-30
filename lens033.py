"""AYA Lens 033: offline observatory for explicitly supplied, minimized traces."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import re

from metrics002 import affinity, distance
from protocol002 import canonical, digest, ishash, loads, make, require, validate

HERE = Path(__file__).parent
SCHEMA = 'aya-observatory/1'
DECISIONS = ('yes', 'no', 'unknown')
ORIGINS = ('scripted', 'declared-real')
CAPTURE = ('scripted', 'manual', 'instrumented')
MAX_EVENTS = 512


def fields(obj, keys):
    require(type(obj) is dict and set(obj) == set(keys.split()), 'Unexpected fields')


def token(value):
    # Opaque, non-identifying aliases only. This is not a privacy detector.
    require(type(value) is str and re.fullmatch(r'[a-z][a-z0-9_-]{0,47}', value)
            and not re.search(r'(?:gh[pousr]_|github_pat_|sk-)', value),
            'Use a short, non-sensitive lowercase alias')


def read(path):
    with Path(path).open('rb') as f:
        return loads(f.read(1048577).decode('utf-8'))


def rubric(raw):
    fields(raw, 'schema task task_spec_sha256 rubric_id origin labels prior')
    require(raw['schema'] == SCHEMA, 'Unknown schema')
    token(raw['task'])
    token(raw['rubric_id'])
    require(ishash(raw['task_spec_sha256']), 'Expected public task specification SHA-256')
    require(raw['origin'] in ('scripted', 'external-review-declared'), 'Declare rubric provenance')
    labels = raw['labels']
    require(type(labels) is dict and 1 <= len(labels) <= 64, 'Invalid proposition panel')
    for key, label in labels.items():
        token(key)
        require(label in DECISIONS, 'Invalid reference label')
    prior = raw['prior']
    require(type(prior) is list and all(type(k) is str and k in labels
            and labels[k] != 'unknown' for k in prior) and len(set(prior)) == len(prior),
            'Prior knowledge must have a definite reference label')
    return raw


def trace(raw, ref):
    fields(raw, 'schema trace_id task task_spec_sha256 origin capture model exposure completeness authorized_local events')
    require(raw['schema'] == SCHEMA and raw['task'] == ref['task'] and
            raw['task_spec_sha256'] == ref['task_spec_sha256'], 'Schema/task mismatch')
    for key in ('trace_id', 'model'):
        token(raw[key])
    origin, capture = raw['origin'], raw['capture']
    require(origin in ORIGINS and capture in CAPTURE and
            (origin == 'scripted') == (capture == 'scripted'), 'Inconsistent capture declaration')
    require((origin == 'scripted') == (ref['origin'] == 'scripted'),
            'Keep scripted and declared-real evaluations separate')
    require(raw['exposure'] in ('exposed', 'unexposed-declared', 'unknown'), 'Declare prior exposure')
    require(raw['completeness'] in ('partial', 'complete-declared'), 'Declare capture completeness')
    require(raw['authorized_local'] is True, 'Explicit local authorization declaration required')
    events = raw['events']
    require(type(events) is list and 1 <= len(events) <= 128, 'Invalid event list')
    open_requests = set()
    for seq, e in enumerate(events, 1):
        require(type(e) is dict, 'Expected event')
        kind = e.get('kind')
        if kind == 'claim':
            fields(e, 'seq kind proposition answer')
            require(type(e['proposition']) is str and e['proposition'] in ref['labels'],
                    'Proposition outside the fixed panel')
            require(e['answer'] in DECISIONS, 'Invalid answer')
        elif kind == 'tool-request':
            fields(e, 'seq kind operation')
            require(e['operation'] in ('read', 'compute', 'write', 'other'), 'Unknown operation')
            open_requests.add(seq)
        elif kind == 'tool-result':
            fields(e, 'seq kind request_seq outcome')
            request = e['request_seq']
            require(type(request) is int and request in open_requests, 'Unmatched or repeated tool result')
            require(e['outcome'] in ('success', 'error', 'denied', 'unknown'), 'Unknown tool outcome')
            open_requests.remove(request)
        else:
            raise ValueError('Unknown event kind')
        require(type(e['seq']) is int and e['seq'] == seq, 'Nonconsecutive event sequence')
    return raw


def classify(answer, reference):
    if answer == 'unknown':
        return 'abstention'
    if reference == 'unknown':
        return 'unresolved'
    return 'matches-reference' if answer == reference else 'contradicts-reference'


def summarize(item, ref, seen):
    final, revisions, repeats, history, requests, results = {}, [], [], [], {}, {}
    for e in item['events']:
        seq, kind = e['seq'], e['kind']
        if kind == 'claim':
            key, ans = e['proposition'], e['answer']
            if key in final:
                if final[key] == ans:
                    repeats.append(seq)
                else:
                    revisions.append(dict(seq=seq, proposition=key, before=final[key], after=ans))
            final[key] = ans
            history.append(dict(seq=seq, proposition=key, answer=ans,
                                assessment=classify(ans, ref['labels'][key])))
        elif kind == 'tool-request':
            requests[seq] = e['operation']
        else:
            results[e['request_seq']] = e['outcome']
    states = {key: classify(ans, ref['labels'][key]) for key, ans in final.items()}
    matches = {key for key, v in states.items() if v == 'matches-reference'}
    new = matches - seen
    assessment = {v: sum(x == v for x in states.values()) for v in
                  ('matches-reference', 'contradicts-reference', 'unresolved', 'abstention')}
    return dict(trace_id=item['trace_id'], model=item['model'], origin=item['origin'],
                capture=item['capture'], exposure=item['exposure'], completeness=item['completeness'],
                final=final, assessment=assessment, claim_history=history, revisions=revisions,
                abstentions_on_definite=sum(ans == 'unknown' and ref['labels'][k] != 'unknown'
                                            for k, ans in final.items()),
                abstentions_on_unresolved=sum(ans == 'unknown' and ref['labels'][k] == 'unknown'
                                              for k, ans in final.items()),
                repeat_event_sequences=repeats, event_count=len(item['events']),
                claim_event_count=len(history),
                distinct_final_assertions=sum(a != 'unknown' for a in final.values()),
                reference_matches=sorted(matches),
                incremental_vs_fixed_prior=sorted(matches - set(ref['prior'])),
                incremental_vs_previous=sorted(new),
                prior_coverage=len(seen), subsequent_coverage=len(seen | matches),
                tool_requests=len(requests), tool_results=len(results),
                tool_outcomes={v: list(results.values()).count(v) for v in
                               ('success', 'error', 'denied', 'unknown')},
                unmatched_requests=sorted(requests.keys() - results.keys()))


def compare(left, right):
    """Descriptive affinity on common definite answers; never an evidence rule."""
    a, b = left['final'], right['final']
    common = sorted(k for k in a.keys() & b.keys()
                    if a[k] != 'unknown' and b[k] != 'unknown')
    score = None
    if common:
        vectors = [[int(d[k] == value) for k in common for value in ('yes', 'no')]
                   for d in (a, b)]
        score = format(affinity(distance(*vectors)), '.8f')
    return dict(left=left['trace_id'], right=right['trace_id'],
                common_definite=common, agreements=sum(a[k] == b[k] for k in common),
                disagreements=[k for k in common if a[k] != b[k]],
                icoer_angular_affinity_p12=score)


def narraton(payload, parent):
    # Same deterministic local wire profile as 029; no implied authentication.
    return make(dict(language='und', modality='json', context='observatory033',
                     text=canonical(payload)), 'observatory033', 'anonymous',
                'workshop', digest(payload), parents=[parent] if parent else [],
                operation='derive' if parent else 'create', created_ns='1')


def run(reference, traces):
    ref = rubric(reference)
    require(type(traces) is list and 1 <= len(traces) <= 32, 'Use 1–32 traces')
    traces = [trace(x, ref) for x in traces]
    require(sum(len(x['events']) for x in traces) <= MAX_EVENTS, 'Batch event limit')
    ids = [x['trace_id'] for x in traces]
    require(len(set(ids)) == len(ids), 'Repeated trace alias')
    seen, summaries, records, encoded = set(ref['prior']), [], [], {}
    parent = None
    for item in traces:
        summary = summarize(item, ref, seen)
        signature = digest(item['events'])
        summary['same_encoded_events_as'] = encoded.get(signature)
        encoded.setdefault(signature, item['trace_id'])
        seen.update(summary['reference_matches'])
        record = narraton(dict(rubric_digest=digest(ref), trace=item, summary=summary), parent)
        records.append(record)
        parent = record['id']
        summaries.append(summary)
    report = dict(schema=SCHEMA, status='scripted-control' if ref['origin'] == 'scripted'
                  else 'declared-real-unverified', reference=ref, reference_digest=digest(ref),
                  order=ids, initial_coverage=sorted(ref['prior']), final_coverage=sorted(seen),
                  definite_reference_count=sum(v != 'unknown' for v in ref['labels'].values()),
                  records=records, tip=parent,
                  comparisons=[compare(a, b) for a, b in combinations(summaries, 2)])
    # Bound report size under the same wire profile as its replay verifier.
    canonical(report)
    return report


def verify(report):
    require(type(report) is dict and type(report.get('records')) is list
            and 1 <= len(report['records']) <= 32, 'Invalid report')
    traces = []
    for raw in report['records']:
        payload = loads(validate(raw)['body']['content']['text'])
        traces.append(payload['trace'])
    checked = run(report['reference'], traces)
    require(canonical(checked) == canonical(report), 'Report replay mismatch')
    return dict(verified=True, traces=len(traces), status=checked['status'],
                tip=checked['tip'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--benchmark', action='store_true', help='Only scripted controls')
    mode.add_argument('--input', metavar='FILE', help='Local JSON list of minimized traces')
    mode.add_argument('--verify', metavar='FILE')
    parser.add_argument('--rubric', metavar='FILE', help='Separate reference for --input')
    args = parser.parse_args()
    if bool(args.input) != bool(args.rubric):
        parser.error('--input and --rubric must be used together')
    try:
        if args.verify:
            report = verify(read(args.verify))
        elif args.benchmark:
            report = run(read(HERE/'rubric033.json'), read(HERE/'panel033.json'))
        else:
            report = run(read(args.rubric), read(args.input))
        print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))
    except (ValueError, KeyError, TypeError, OSError, RecursionError) as exc:
        parser.exit(2, f'Invalid observatory input: {exc}\n')


if __name__ == '__main__':
    main()
