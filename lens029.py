"""AYA Lens 029. Local observation, voluntary exchange and replayable collective memory."""
import argparse
import json
import re
import unicodedata
from urllib.request import urlopen

import lens026
import lens027
import lens028 as mirror
from memorial import SITE, format_issue, integer
from protocol002 import canonical, digest, loads, make, require

HERE = mirror.HERE
MARK = 'AYA029 '
TEXT = ('question','relation','disagreement','proposal')


def narraton(data, context, parent=None):
    content = dict(language='und',modality='json',context=context,text=canonical(data))
    return make(content,context,'anonymous','workshop',digest(data),
                parents=[parent] if parent else [],operation='derive' if parent else 'create',
                created_ns='1')


def observe(trace):
    """Private summary. No transfer from this object into the public draft."""
    if isinstance(trace,list):
        checked = mirror.verify(trace)
        info = dict(lens=28,visits=len(checked),comparison=checked[-1].get('comparison'),
                    probes=[x['probe'] for x in checked[-1]['report']['adaptive']['probes']],
                    compatible=len(checked[-1]['report']['adaptive']['compatible']))
    elif 'policy' in trace:
        checked = lens027.verify(trace)
        info = dict(lens=27,target=checked['event']['target'],policy=checked['policy'],
                    steps=[{k:r.get(k) for k in ('query','answered_pair','reply','strategy','verdict')}
                           for r in checked['steps']],diagnostic=checked['diagnostic'])
    else:
        checked = lens026.verify(trace)
        d = checked.get('diagnostic',{})
        info = dict(lens=26,target=checked['event']['target'],mode=checked['mode'],
                    steps=[r['id'] for r in checked['steps']],verdict=checked['verdict'],
                    participant_answers=d.get('participant_answers',0),
                    query=d.get('plan',{}).get('query'),sources=d.get('sources',{}),
                    worlds=checked['worlds'])
    info['trace_digest'] = digest(json.dumps(checked,sort_keys=True,allow_nan=False))
    return narraton(info,'private029')


def registered(i):
    """Recognize numbered editions without importing visitor-selected modules."""
    return type(i) is int and 1 <= i <= 999 and (
        i == 1 or (HERE / f'lens{i:03}.py').is_file())


def card(raw):
    require(type(raw) is dict and {'origin','path','question'}<=set(raw)
            and set(raw)<={'origin','path','case',*TEXT},'Expected a separate passage card')
    require(raw['origin'] in ('scripted','visitor','mixed'),'Declare origin')
    path = raw['path']
    require(type(path) is list and 1<=len(path)<=64 and
            all(registered(i) for i in path),'Use registered Lens numbers in path')
    out = dict(origin=raw['origin'],path=path)
    for field in TEXT:
        if field in raw:
            value = raw[field]
            require(type(value) is str and value.strip() and value.isprintable(),'Use plain text')
            out[field] = unicodedata.normalize('NFC',value.strip())
    if 'case' in raw:
        case = raw['case']
        if isinstance(case, dict) and 'expected' in case:
            # Open cases only. This redundant annotation never enters the solver.
            require(case['expected'] == 'unknown', 'Only open cases can enter the mirror')
            case = {k:v for k,v in case.items() if k != 'expected'}
        out['case'] = mirror.normalize(case)
    body = MARK + canonical(out)
    require(len(body.encode('utf-16-le'))<=3600 and
            not re.search(r'[@<>`]|https?:|www\.|github_pat_|gh[pousr]_|sk-[\w-]{12}|BEGIN .*PRIVATE KEY|\d{10,}',
                          body,re.I),'Remove sensitive content or shorten the card')
    return out


def draft(raw):
    data = card(raw)
    out = dict(kind='Reflexão',title='AYA Lens 029 passage',body=MARK+canonical(data),
               author='',reply=None,consent=False)
    format_issue(dict(out,id=1))
    return out


def collect(page):
    """Parse one public page. Quarantine bad markers, ignore unrelated text."""
    require(type(page) is dict and page.get('version')==1 and type(page.get('entries')) is list
            and len(page['entries'])<=50,'Invalid Memorial page')
    records, rejected = [], []
    for index,row in enumerate(page['entries']):
        if not isinstance(row,dict) or not str(row.get('body','')).startswith(MARK):
            continue
        try:
            require(integer(row['id']),'Invalid id')
            data = card(loads(row['body'][len(MARK):]))
            records.append(dict(id=row['id'],card=data))
        except (ValueError,KeyError,TypeError,RecursionError):
            rejected.append(index)
    return dict(records=records,rejected_indices=rejected,next=page.get('next'))


def select(inbox, number):
    matches = [r['card'] for r in inbox['records'] if r['id']==number]
    require(integer(number) and len(matches)==1,'Expected one matching Memorial id')
    return card(matches[0])


def public_page(before):
    require(before is None or integer(before),'Invalid cursor')
    url = SITE+'/api/memorial'+('' if before is None else f'?before={before}')
    with urlopen(url,timeout=15) as response:
        return loads(response.read(1000001).decode('utf-8'))


def ledger(cards):
    """Rebuild from the published full-panel equivalence class. Each case is isolated."""
    require(type(cards) is list and len(cards)<=32,'Use up to 32 cards per ledger')
    baseline = mirror.read(HERE/'return028.json')[-1]
    report = baseline['report']
    live = [tuple(c) for c in report['equivalent_on_all']]
    known = set(map(digest,report['probes']+report['held']))
    parent = baseline['id']
    records, ids = [], set()
    for raw in cards:
        data = card(raw)
        key = digest(data)
        if key in ids:
            continue
        ids.add(key)
        result = dict(before=len(live),status='reflection',query=None)
        if 'case' in data:
            case = data['case']
            identity = digest(case)
            if identity in known:
                result['status'] = 'known case'
            else:
                known.add(identity)
                table = mirror.predictions(case)
                q = lens026.visit(case)['diagnostic']['plan']['query']
                survivors = [c for c in live if table[c]==q]
                require(survivors and table[mirror.GENERATORS]==q,'Planner mismatch')
                result.update(query=q,status='distinguishing' if len(survivors)<len(live)
                              else 'same predictions',worlds=mirror.compatible(
                                  case['observed'],case['absent']).bit_count())
                live = survivors
        result['after'] = len(live)
        payload = dict(card=data,impact=result)
        n = narraton(payload,'passage029',parent)
        records.append(dict(narraton=n,impact=result))
        parent = n['id']
    return json.loads(json.dumps(dict(baseline=baseline['id'],records=records,
                                      compatible=live,unique_cards=len(records))))


def verify(book):
    cards = [loads(r['narraton']['body']['content']['text'])['card'] for r in book['records']]
    require(canonical(book)==canonical(ledger(cards)),'Ledger replay mismatch')
    return cards


def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    for flag in ('observe','draft','feed','verify'):
        group.add_argument('--'+flag)
    group.add_argument('--memorial',action='store_true')
    group.add_argument('--accept',nargs='+')
    p.add_argument('--select',type=int)
    p.add_argument('--previous')
    p.add_argument('--before',type=int)
    a = p.parse_args()
    read = mirror.read
    try:
        require(a.select is None or a.feed or a.memorial,'Use --select with a feed')
        require(not a.previous or a.accept,'Use --previous with --accept')
        require(a.before is None or a.memorial,'Use --before with --memorial')
        if a.observe:
            out = observe(read(a.observe))
        elif a.draft:
            out = draft(read(a.draft))
        elif a.feed or a.memorial:
            out = collect(read(a.feed) if a.feed else public_page(a.before))
            if a.select is not None:
                out = select(out,a.select)
        elif a.verify:
            out = dict(verified=True,unique_cards=len(verify(read(a.verify))))
        elif a.accept:
            prior = verify(read(a.previous)) if a.previous else []
            out = ledger(prior+[read(f) for f in a.accept])
        else:
            out = ledger([read(HERE/'passage029.json')])
        print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
    except (ValueError,TypeError,KeyError,OSError,IndexError,RecursionError) as error:
        p.error(str(error))


if __name__=='__main__':
    main()
