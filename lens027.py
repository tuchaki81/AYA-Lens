"""Open, replayable self-observation of the Lens 026 integral proposal policy."""
import argparse
from collections import Counter, defaultdict
import json

from lens020 import MASK, classify, compatible
from lens024 import dreams, options
from lens026 import HERE, GENERATORS, parse, stage, read, digest, require
from planning026 import additional, decide, tasks

DEFAULT = HERE / 'visit026.json'
REPLIES = ('idea','skip','yes','no','check-yes','check-no')
POLICIES = ('original', 'filter', 'adaptive')


def partition(m, q):
    """Two questions with the same split up to inversion reveal the same worlds."""
    return min(m & MASK[q], m & ~MASK[q])


def inspect(yes, no, ideas, target, attempts, policy):
    m = compatible(yes, no)
    verdict = classify(m, target) if m else 'conflict'
    row = dict(worlds=m.bit_count(), verdict=verdict, ideas=sorted(ideas),
               query=None, solved=0, attempts=len(attempts))
    if verdict != 'unknown':
        return dict(row, status=verdict)
    risks = {r['query']: r for r in options(m, target)}
    scores = {q: row['worlds'] - r['total'] for q, r in risks.items()}
    sources = defaultdict(list)
    state = (yes, set(), no, ideas, target, {})
    for i in GENERATORS:
        for q in stage(i, state)['proposals']:
            if q in risks:
                sources[q].append(i)
    original = decide(m, target, {q:scores[q] for q in sources})
    first = original['query']
    tried = {r['query'] for r in attempts}
    seen = {partition(m, q) for q in tried}
    repeated = first in tried
    fixed = first in ideas
    equivalent = bool(first and partition(m, first) in seen)
    trigger = 'idle' if not first else 'fixed' if fixed else (
        'repeat' if repeated else 'same_split' if equivalent else 'none')
    # Preserve the strongest verification opportunity independently of novelty.
    check = decide(m, target, scores)
    if first and original['solved']==check['solved']:
        check['query'] = first
    row.update(verification=check, original=original, trigger=trigger, repeated=repeated,
               attempted=sorted(tried), paused_sources=[], strategy='original')
    q = first
    if policy == 'filter' and (fixed or repeated):
        q = decide(m, target, {p:scores[p] for p in sources
                                if p not in tried | ideas})['query']
        row['strategy'] = 'filter'
    if policy == 'adaptive' and trigger != 'none':
        # Pause the last route for one repair, with a fallback to its other proposals.
        paused = set(attempts[-1]['sources']) if attempts else set()
        row['paused_sources'] = sorted(paused)
        blocked = (tried | ideas) - yes
        # Rebuild from evidence and the complements of attempted queries.
        flips = {''.join(sorted(str(9-int(v)) for v in p)):p for p in sorted(tried)}
        seeds = yes | (flips.keys() - blocked - {target})
        tree = dreams(seeds, blocked | {target}, 3)
        routes = {}
        for p in risks.keys() - blocked:
            if partition(m, p) in seen:
                continue
            active = [i for i in sources.get(p, []) if i not in paused]
            if active:
                routes[p] = (0, 'active', active)
            elif p in flips or p in tree:
                routes[p] = (1, 'divergent', ['dream'])
            elif p in sources:
                routes[p] = (2, 'reactivated', sources[p])
            else:
                routes[p] = (3, 'unrestricted', ['all'])
        def rank(p):
            r = risks[p]
            return (-scores[p], r['worst'], -r['gain'], routes[p][0], p)
        q = min(routes, key=rank, default=None)
        if q:
            _, row['strategy'], row['sources'] = routes[q]
            if row['strategy'] == 'divergent':
                row['origin'] = dict(flips=flips, tree=tree)
        row['eligible'] = len(routes)
    if not q:
        row['strategy'] = 'stop'
        return dict(row, status='exhausted' if policy=='adaptive' else 'idle')
    row.setdefault('sources', sources[q])
    return dict(row, status='open', query=q, solved=scores[q], risk=risks[q],
                novel_split=partition(m, q) not in seen,
                coverage_delta=scores[q]-original['solved'])


def run(event, replies=(), policy='adaptive'):
    require(policy in POLICIES and len(replies)<=32, 'Invalid policy or too many replies')
    require(set(event) <= {'observed','absent','verified_additions','ideas','target'},
            'Use a fresh public case without answers or previous links')
    obs, extra, no, ideas, t, _ = parse(event)
    yes = obs | extra
    rows, attempts = [], []
    parent = digest(dict(event=event, policy=policy))
    for index in range(len(replies)+1):
        row = inspect(yes, no, ideas, t, attempts, policy)
        row.update(observed=sorted(yes), absent=sorted(no), parent=parent)
        rows.append(row)
        if index < len(replies):
            reply = replies[index]
            require(reply in REPLIES, 'Invalid reply')
            q = row.get('verification',{}).get('query') if reply.startswith('check-') else row['query']
            require(q, 'No pending query for that reply')
            row.update(reply=reply, answered_pair=q)
            if reply in ('idea','skip'):
                attempts.append(row)
                if reply=='idea':
                    ideas.add(q)
            else:
                (yes if reply.endswith('yes') else no).add(q)
                attempts = []
        parent = row['id'] = digest(json.dumps(row,sort_keys=True,allow_nan=False))
    return dict(event=event, policy=policy, replies=list(replies), steps=rows,
                diagnostic=dict(repairs=sum(r.get('strategy') in
                    ('active','divergent','reactivated','unrestricted') and bool(r['query']) for r in rows),
                    repeated_splits=sum(r.get('novel_split') is False for r in rows),
                    verified_replies=sum(v not in ('idea','skip') for v in replies),
                    final_worlds=rows[-1]['worlds'], verdict=rows[-1]['verdict']))


def verify(trace):
    replay = run(trace['event'], trace['replies'], trace['policy'])
    require(json.dumps(trace,sort_keys=True)==json.dumps(replay,sort_keys=True), 'Replay mismatch')
    return replay


def benchmark():
    """Paired proposal audit after up to two original idea replies per base."""
    stats = {p:Counter() for p in POLICIES}
    verification = Counter()
    triggers = Counter()
    cases = []
    for base in additional():
        y,t,m = min(tasks([base]), key=lambda item:digest(['027',*sorted(base),item[1]]))
        ideas, attempts = set(), []
        for _ in range(2):
            r = inspect(y,set(),ideas,t,attempts,'original')
            if not r['query']:
                break
            attempts.append(r)
            ideas.add(r['query'])
        case = dict(base=sorted(y), target=t, history=[a['query'] for a in attempts])
        for policy in POLICIES:
            r = inspect(y,set(),ideas,t,attempts,policy)
            if policy=='original':
                triggers[r['trigger']] += 1
                check = r['verification']
                case['verification'] = [check['query'],check['solved']]
                verification.update(dict(solved=check['solved'], idle=int(not check['query'])))
            stats[policy].update(dict(tasks=1, worlds=m.bit_count(), solved=r['solved'],
                                      idle=int(not r['query']), novel=int(r.get('novel_split',False)),
                                      repeat=int(r.get('novel_split') is False)))
            case[policy] = [r['query'],r['solved'],r['strategy']]
        cases.append(case)
    return dict(triggers=triggers, policies=stats, verification=verification, cases=cases)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--input')
    mode.add_argument('--return-from')
    mode.add_argument('--verify')
    mode.add_argument('--benchmark',action='store_true')
    p.add_argument('--policy', choices=POLICIES)
    p.add_argument('--reply', nargs='+', choices=REPLIES)
    a = p.parse_args()
    try:
        if a.verify or a.benchmark:
            require(not a.reply and not a.policy,'Unexpected policy or reply')
            out = dict(verified=True,diagnostic=verify(read(a.verify))['diagnostic']) if a.verify else benchmark()
        elif a.return_from:
            require(a.reply and not a.policy,'Supply replies and keep the original policy')
            old = verify(read(a.return_from))
            out = run(old['event'],old['replies']+a.reply,old['policy'])
        else:
            out = run(read(a.input or DEFAULT),a.reply or [],a.policy or 'adaptive')
        print(json.dumps(out,indent=2,allow_nan=False))
    except (KeyError,TypeError,ValueError,OSError) as e:
        p.error(str(e))


if __name__=='__main__':
    main()
