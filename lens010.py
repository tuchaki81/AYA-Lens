"""AYA Lens 010. Open associative memory over the shared 009 cube."""
import argparse
from itertools import combinations
import json
from math import log2
from pathlib import Path
import re
import sqlite3

from lens import CUBE, PAIRS, family, classify
from memorial import SITE, get, integer

BASE = {'13', '15', '24', '37'}
DEMO = {'12', '23'}
MARK = 'AYA010 oficina009 '


def read_feed(fetch=get):
    """Only explicit, scoped pairs enter imagination. Never use posts as facts."""
    sources = {}
    cursor = None
    for _ in range(100):
        page = fetch(SITE + '/api/memorial' + (f'?before={cursor}' if cursor else ''))
        if page['version'] != 1:
            raise ValueError('Versão desconhecida do Memorial')
        for row in page['entries']:
            if not integer(row['id']):
                raise ValueError('Identificador inválido')
            for line in row['body'].splitlines():
                if re.fullmatch(MARK + r'[1-8]{2}( [1-8]{2}){0,27}', line):
                    pairs = set(line[len(MARK):].split())
                    if pairs <= PAIRS:
                        sources.setdefault(str(row['id']), set()).update(pairs)
        nxt = page['next']
        if nxt is None:
            return {k: sorted(v) for k, v in sources.items()}
        if not integer(nxt) or (cursor and nxt >= cursor):
            raise ValueError('Paginação inválida')
        cursor = nxt
    raise ValueError('Limite de páginas atingido')


def imagine(seeds, depth):
    """Synchronous rounds. A shared vertex suggests a question, never a proof."""
    known = set(seeds)
    dreams = {}
    for level in range(1, depth + 1):
        new = {}
        for a, b in combinations(sorted(known), 2):
            ends = set(a) ^ set(b)
            if len(ends) != 2:
                continue
            pair = ''.join(sorted(ends))
            if pair not in known:
                new.setdefault(pair, dict(level=level, parents=[]))['parents'].append([a, b])
        if not new:
            break
        dreams.update(new)
        known.update(new)
    return dreams


def entropy(gs, target):
    p = sum(target in g for g in gs) / len(gs)
    return -sum(x * log2(x) for x in (p, 1-p) if x)


def curiosity(gs, target):
    """Maximize expected reduction of target uncertainty under a uniform prior."""
    h = entropy(gs, target)
    best = None
    for e in sorted(PAIRS - {target}):
        branches = [[g for g in gs if (e in g) == flag] for flag in (True, False)]
        if not all(branches):
            continue
        gain = round(h - sum(len(b) * entropy(b, target) for b in branches) / len(gs), 12)
        if gain > 0 and (best is None or gain > best['bits']):
            best = dict(pair=e, bits=gain, if_present=classify(branches[0], target),
                        if_absent=classify(branches[1], target))
    return best


def cycle(history, ideas=(), observed=(), absent=(), sources=None, depth=2, target=None):
    if type(depth) is not int or not 1 <= depth <= 7:
        raise ValueError('Profundidade de 1 a 7')
    sources = sources or {}
    inputs = set(ideas).union(*sources.values())
    if not (inputs | set(observed) | set(absent)) <= PAIRS or (
            target is not None and target not in PAIRS):
        raise ValueError('Pares em ordem crescente de 1 a 8')
    previous = history[-1] if history else {}
    yes = BASE | set(previous.get('observed', [])) | set(observed)
    no = set(previous.get('absent', [])) | set(absent)
    gs = [g for g in family(yes) if not g & no]
    if not gs:
        raise ValueError('Evidência incompatível. Use outra memória para outro cubo.')
    # One-hop recall by shared endpoints. Revisit unresolved ideas after new evidence.
    cue = inputs | set(observed) | set(absent)
    if target:
        cue.add(target)
    vertices = set(''.join(cue or yes))
    past = {}
    for event in history:
        for pair, status in event['results'].items():
            past[pair] = (event['visit'], status)
    recalled = {e: dict(visit=i, prior=s) for e, (i, s) in sorted(past.items())
                if e not in BASE and (vertices.intersection(e) or (s == 'unknown' and (observed or absent)))}
    seeds = yes | inputs | set(recalled)

    dreams = imagine(seeds, depth)
    # Keep the entire evidence base independent from all generated candidates.
    results = {e: classify(gs, e) for e in sorted(((seeds | dreams.keys()) - BASE) | ({target} if target else set()))}
    changes = {e: [r['prior'], results[e]] for e, r in recalled.items()
               if results[e] != r['prior']}
    if target is None:
        pool = [e for e in results if results[e] == 'unknown']
        # Prioritize questions born from two still-open dreams.
        def recursive(e):
            return any(all(p in dreams and results[p] == 'unknown' for p in parents)
                       for parents in dreams.get(e, {}).get('parents', []))

        target = max(pool, key=lambda e: (e not in past and e in dreams,
                     recursive(e), entropy(gs, e), dreams.get(e, {}).get('level', 0)), default=None)
    probe = curiosity(gs, target) if target else None
    evidence = {}
    if target:
        for g in gs:
            evidence.setdefault('yes' if target in g else 'no', sorted(g))
    report = dict(visit=len(history)+1, observed=sorted(yes), absent=sorted(no),
                  ideas=sorted(set(ideas)), memorial=sources, recall=recalled,
                  dreams=dreams, depth=depth, results=results, changes=changes,
                  worlds=len(gs), inspiration=target, witnesses=evidence, curiosity=probe)
    if target:
        report['draft'] = dict(kind='Hipótese', title=f'Oficina 009 · ligação {target}',
            body=f'AYA010 oficina009 {target}\nPresentes {", ".join(sorted(yes))}. '
                 f'Ausentes {", ".join(sorted(no)) or "nenhuma declarada"}. '
                 f'{len(gs)} cubos compatíveis. Resultado para {target} = {results[target]}. '
                 + (f'Investigar {probe["pair"]}.' if probe else 'Revisão aberta.'),
            author='', reply=None, consent=False)
    return report


def simulate(depth=2, target=None, ideas=DEMO):
    """Closed demonstration. Only query the reference after selecting a probe."""
    trail = [cycle([], ideas=ideas, depth=depth, target=target)]
    while trail[-1]['curiosity']:
        pair = trail[-1]['curiosity']['pair']
        update = {'observed' if pair in CUBE else 'absent': [pair]}
        trail.append(cycle(trail, depth=depth, target=trail[0]['inspiration'], **update))
    return dict(simulation=True, reference=sorted(CUBE), visits=trail)


def visit(path=None, **kwargs):
    if path is None:
        return cycle([], **kwargs)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS aya010 (id INTEGER PRIMARY KEY, event TEXT)')
            history = [json.loads(r[0]) for r in db.execute('SELECT event FROM aya010 ORDER BY id')]
            report = cycle(history, **kwargs)
            db.execute('INSERT INTO aya010(event) VALUES (?)', (json.dumps(report),))
        return report
    finally:
        db.close()


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--memory', type=Path)
    p.add_argument('--ideas', nargs='*', default=None)
    p.add_argument('--observed', nargs='+', default=[])
    p.add_argument('--absent', nargs='+', default=[])
    p.add_argument('--target')
    p.add_argument('--depth', type=int, default=2)
    p.add_argument('--memorial', action='store_true')
    p.add_argument('--simulate', action='store_true')
    a = p.parse_args()
    if a.simulate:
        if a.memory or a.memorial or a.observed or a.absent:
            p.error('Simulação isolada da memória e das observações externas')
    try:
        sources = read_feed() if a.memorial else {}
        ideas = a.ideas if a.ideas is not None else ([] if a.memorial else DEMO)
        if a.simulate:
            out = simulate(a.depth, a.target, ideas)
        else:
            out = visit(a.memory, ideas=ideas, observed=a.observed, absent=a.absent,
                        sources=sources, depth=a.depth, target=a.target)
    except (ValueError, KeyError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))
