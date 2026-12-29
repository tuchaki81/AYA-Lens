"""AYA Lens 011. Finite-horizon curiosity and cooperative imagination."""
import argparse
from functools import lru_cache
from itertools import combinations
import json
from pathlib import Path
import re
import sqlite3

from lens import CUBE, PAIRS, classify, family
from lens010 import BASE, curiosity, imagine, MARK
from memorial import SITE, integer, get

WORLDS = tuple(family(BASE))
DEMO = {'demo-12': ['12'], 'demo-18': ['18']}


def split(gs, edge):
    return tuple(tuple(g for g in gs if (edge in g) == flag) for flag in (True, False))


@lru_cache(maxsize=16384)
def plan(gs, target, horizon, greedy=False):
    """Optimize resolved worlds, then total query cost, then lexical order."""
    if not gs or target not in PAIRS or type(horizon) is not int or not 0 <= horizon <= 5:
        raise ValueError('Estado, alvo ou horizonte inválido')
    if classify(gs, target) != 'unknown':
        return len(gs), 0, None
    best = (0, 0, None)
    if not horizon:
        return best
    options = sorted(PAIRS - {target})
    if greedy:
        probe = curiosity(gs, target)
        options = [probe['pair']] if probe else []
    for pair in options:
        branches = split(gs, pair)
        if not all(branches):
            continue
        a, b = (plan(branch, target, horizon-1, greedy) for branch in branches)
        score, cost = a[0]+b[0], len(gs)+a[1]+b[1]
        if (score, -cost) > (best[0], -best[1]):
            best = score, cost, pair
    return best


def tree(gs, target, horizon, greedy=False):
    score, cost, pair = plan(gs, target, horizon, greedy)
    node = dict(worlds=len(gs), verdict=classify(gs, target), solved=score,
                unresolved=len(gs)-score, total_queries=cost, query=pair)
    if pair:
        yes, no = split(gs, pair)
        node.update(present=tree(yes, target, horizon-1, greedy),
                    absent=tree(no, target, horizon-1, greedy))
    return node


def benchmark(horizon):
    rows = {}
    for target in sorted(PAIRS):
        if classify(WORLDS, target) == 'unknown':
            rows[target] = {name: list(plan(WORLDS, target, horizon, greedy))
                            for name, greedy in [('010', True), ('011', False)]}
    totals = {}
    for name in ('010', '011'):
        solved = sum(row[name][0] for row in rows.values())
        cost = sum(row[name][1] for row in rows.values())
        n = len(rows)*len(WORLDS)
        totals[name] = dict(scenarios=n, solved=solved, unresolved=n-solved,
                            queries=cost, mean=cost/n)
    return dict(horizon=horizon, totals=totals, targets=rows)


def minimum(dreams, gs=WORLDS, reference=CUBE):
    """All shortest certificates for this reference, not an adaptive strategy."""
    if reference not in gs:
        raise ValueError('Referência incompatível')
    candidates = sorted(e for e in dreams if classify(gs, e) == 'unknown')
    for n in range(len(gs)):
        answers = []
        for subset in combinations(candidates, n):
            if all(any((e in reference) != (e in g) for e in subset)
                   for g in gs if g != reference):
                answers.append({e: e in reference for e in subset})
        if answers:
            return answers
    return []


def compare(sources, depth, gs=WORLDS):
    if type(depth) is not int or not 1 <= depth <= 7:
        raise ValueError('Profundidade inválida')
    origins = {}
    for key, pairs in sorted(sources.items()):
        if not set(pairs) <= PAIRS:
            raise ValueError('Par inválido')
        for e in sorted(set(pairs)):
            origins.setdefault(e, []).append(key)

    def reach(pairs):
        seeds = BASE | set(pairs)
        return sorted((seeds | imagine(seeds, depth).keys()) - BASE)

    single = {key: reach(pairs) for key, pairs in sources.items()}
    alone = set(reach([])).union(*single.values())
    dreams = imagine(BASE | origins.keys(), depth)
    joint = reach(origins)
    return dict(origins=origins, baseline=reach([]), individual=single,
                joint=joint, joint_only=sorted(set(joint)-alone), dreams=dreams,
                verdicts={e: classify(gs, e) for e in joint})


def contributions(fetch=get):
    """Read the shared 010 marker and optional signed conjectures, never facts."""
    sources, records = {}, {}
    cursor = None
    for _ in range(100):
        page = fetch(SITE + '/api/memorial' + (f'?before={cursor}' if cursor else ''))
        if page['version'] != 1:
            raise ValueError('Versão desconhecida')
        for row in page['entries']:
            reply = row.get('reply')
            if not integer(row['id']) or (reply is not None and not integer(reply)):
                raise ValueError('Referência inválida')
            key = str(row['id'])
            ideas, claims = set(), set()
            for line in row['body'].splitlines():
                if re.fullmatch(MARK + r'[1-8]{2}( [1-8]{2}){0,27}', line):
                    pairs = set(line[len(MARK):].split())
                    if pairs <= PAIRS:
                        ideas.update(pairs)
                if re.fullmatch(r'AYA011 oficina009 [+-][1-8]{2}', line) and line[-2:] in PAIRS:
                    claims.add(line[-3:])
                    ideas.add(line[-2:])
            if ideas:
                sources[key] = sorted(ideas)
                records[key] = dict(reply=reply, claims=sorted(claims))
        nxt = page['next']
        if nxt is None:
            return sources, records
        if not integer(nxt) or (cursor and nxt >= cursor):
            raise ValueError('Paginação inválida')
        cursor = nxt
    raise ValueError('Limite de páginas atingido')


def investigate(old, incoming, observed=(), absent=(), depth=2, horizon=2, target=None,
                records=None):
    if not 1 <= horizon <= 5 or (target is not None and target not in PAIRS):
        raise ValueError('Horizonte ou alvo inválido')
    yes = BASE | set(old.get('observed', [])) | set(observed)
    no = set(old.get('absent', [])) | set(absent)
    if not (yes | no) <= PAIRS:
        raise ValueError('Observação inválida')
    gs = tuple(g for g in WORLDS if yes <= g and not no & g)
    if not gs:
        raise ValueError('Observações contraditórias. A visita não foi gravada.')
    sources = dict(old.get('sources', {}))
    for key, pairs in incoming.items():
        normalized = sorted(set(pairs))
        if key in sources and sources[key] != normalized:
            raise ValueError('Origem já registrada com outros pares')
        sources[key] = normalized
    report = compare(sources, depth, gs)
    archive = dict(old.get('records', {}))
    for key, record in (records or {}).items():
        if key in archive and archive[key] != record:
            raise ValueError('Registro divergente para a mesma origem')
        archive[key] = record
    claims = {}
    for key, record in archive.items():
        for claim in record['claims']:
            claims.setdefault(claim, []).append(key)
    report['records'] = archive
    report['disagreements'] = {e: {'yes': claims['+'+e], 'no': claims['-'+e]}
                               for e in sorted(PAIRS) if '+'+e in claims and '-'+e in claims}
    past = old.get('verdicts', {})
    # Revisit even questions that no longer arise at a lower depth.
    for e in past:
        report['verdicts'][e] = classify(gs, e)
    if target is None:
        candidates = report['joint_only'] + sorted(report['verdicts'])
        target = next((e for e in candidates if report['verdicts'][e] == 'unknown'), None)
    report.update(visit=old.get('visit', 0)+1, sources=sources, observed=sorted(yes),
                  absent=sorted(no), worlds=len(gs), target=target, depth=depth,
                  horizon=horizon, inherited=sorted(past))
    if target:
        report['verdicts'][target] = classify(gs, target)
        report['plans'] = {'010': tree(gs, target, horizon, True),
                           '011': tree(gs, target, horizon)}
        report['draft'] = dict(kind='Hipótese', title='Lens 011 · par '+target,
            body=f'AYA010 oficina009 {target}\nPresentes {sorted(yes)}. Ausências verificadas '
                 f'{sorted(no)}. Resultado {report["verdicts"][target]} em {len(gs)} cubos. '
                 f'Horizonte {horizon}. Revisão aberta.', author='', reply=None, consent=False)
    report['changes'] = {e: [v, report['verdicts'][e]] for e,v in past.items()
                         if v != report['verdicts'][e]}
    return report


def visit(path, sources, **options):
    if not path:
        return investigate({}, sources, **options)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    try:
        with db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('CREATE TABLE IF NOT EXISTS aya011(id INTEGER PRIMARY KEY, report TEXT)')
            row = db.execute('SELECT report FROM aya011 ORDER BY id DESC LIMIT 1').fetchone()
            old = json.loads(row[0]) if row else {}
            sources = dict(sources)
            if 'local' in sources:
                sources['visit-'+str(old.get('visit', 0)+1)] = sources.pop('local')
            report = investigate(old, sources, **options)
            db.execute('INSERT INTO aya011(report) VALUES (?)', (json.dumps(report),))
        return report
    finally:
        db.close()


def example():
    return dict(benchmark=[benchmark(h) for h in (1, 2)],
                original_minimum=minimum(imagine(BASE | {'12','23'}, 2)),
                cooperation=investigate({}, DEMO),
                target57=tree(WORLDS, '57', 2))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--depth', type=int, choices=range(1,8), default=2)
    p.add_argument('--horizon', type=int, choices=range(1,6), default=2)
    p.add_argument('--target')
    p.add_argument('--ideas', nargs='+', action='append')
    p.add_argument('--observed', nargs='+', default=[])
    p.add_argument('--absent', nargs='+', default=[])
    p.add_argument('--memory', type=Path)
    p.add_argument('--memorial', action='store_true')
    mode = p.add_mutually_exclusive_group()
    mode.add_argument('--example', action='store_true')
    mode.add_argument('--benchmark', action='store_true')
    mode.add_argument('--minimum', action='store_true')
    a = p.parse_args()
    try:
        if a.example or a.benchmark:
            if a.target or a.ideas or a.observed or a.absent or a.memory or a.memorial:
                p.error('Exemplo e benchmark usam apenas o cenário de referência')
            out = example() if a.example else benchmark(a.horizon)
        else:
            src, records = contributions() if a.memorial else ({}, {})
            for i, pairs in enumerate(a.ideas or []):
                key = 'local' if a.memory else 'input-'+str(i+1)
                if key in src:
                    p.error('Com memória, use uma visita por contribuição local')
                src[key] = pairs
            if not (a.ideas or a.memorial or a.memory):
                src = DEMO
            if a.minimum:
                if a.target or a.memory or a.observed or a.absent:
                    p.error('O mínimo usa o cubo de referência e a base fixa')
                out = minimum(compare(src, a.depth)['dreams'])
            else:
                out = visit(a.memory, src, records=records, observed=a.observed, absent=a.absent,
                            depth=a.depth, horizon=a.horizon, target=a.target)
    except (ValueError, KeyError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))
    print(json.dumps(out, ensure_ascii=False, indent=2))
