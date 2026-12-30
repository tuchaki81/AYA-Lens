"""AYA Lens 031. Voluntary publication, local receipts and behavioral probes."""
import argparse
import json
import sys
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, HTTPRedirectHandler, build_opener

import lens026
import lens028 as mirror
import lens029 as memory
import lens030 as awards
from memorial import SITE, integer
from protocol002 import canonical, digest, loads, require

API = SITE + '/api/memorial'
HERE = lens026.HERE


def read(path):
    with Path(path).open('rb') as f:
        raw = f.read(1_048_577).decode('utf-8').strip()
    if raw.startswith(memory.MARK):
        raw = raw[len(memory.MARK):]
    return loads(raw)


def probe(case, prior=()):
    """Return only the observable action and post-probe version-space size."""
    item = memory.card(dict(origin='scripted', path=[31], question='Probe', case=case))
    book = memory.ledger([*prior, item])
    query = lens026.visit(item['case'])['diagnostic']['plan']['query']
    return dict(query=query, compatible=len(book['compatible']))


def effect(case, live):
    table = mirror.predictions(case)
    q = lens026.visit(case)['diagnostic']['plan']['query']
    require(q == table[mirror.GENERATORS], 'Planner mismatch')
    return frozenset(c for c in live if table[c] != q)


def analyze(cards):
    """Recompute all impacts in order. Compare signatures against a common baseline."""
    book = memory.ledger(cards)
    baseline = memory.ledger([])
    live = list(map(tuple, baseline['compatible']))
    earlier, receipts = [], []
    effects = {}
    for row in book['records']:
        card = loads(row['narraton']['body']['content']['text'])['card']
        case = card.get('case')
        key = digest(card)
        removed = frozenset()
        if case:
            ck = digest(case)
            if ck not in effects:
                effects[ck] = effect(case, live)
            removed = effects[ck]
        links = []
        for previous, lost in earlier:
            tags = []
            if previous['question'].casefold() == card['question'].casefold():
                tags.append('same question')
            if case and case == previous.get('case'):
                tags.append('same case')
            elif removed and removed == lost:
                tags.append('equivalent exclusion')
            elif removed - lost and lost - removed:
                tags.append('complementary exclusions')
            if tags and ('disagreement' in card or 'disagreement' in previous):
                tags.append('declared disagreement')
            if tags:
                links.append(dict(card_id=digest(previous), relations=tags))
        earlier.append((card, removed))
        receipts.append(dict(card_id=key, narraton=row['narraton']['id'],
                             validation='valid', impact=row['impact'], links=links,
                             excluded_from_baseline=len(removed),
                             claims={k:card[k] for k in ('relation','disagreement','proposal') if k in card}))
    return dict(baseline=book['baseline'], before=len(live), after=len(book['compatible']),
                required_sources=sorted(set.intersection(*map(set, book['compatible']))),
                order=[digest(memory.card(c)) for c in cards],
                duplicates=len(cards)-len(receipts), receipts=receipts, ledger=book)


def review(card, prior=(), account=None):
    data = memory.card(card)
    require(data['origin'] != 'scripted' or account is None, 'Demo cards cannot request Seeds')
    payload = awards.draft(account, data) if account is not None else memory.draft(data)
    result = analyze([*prior, data])
    receipt = next(r for r in result['receipts'] if r['card_id']==digest(data))
    duplicate = any(memory.card(c)==data for c in prior)
    if duplicate:
        receipt = dict(receipt, impact=dict(status='duplicate', before=result['after'],
                                           after=result['after'], query=None))
    chain = awards.read(awards.PUBLIC)
    awards.verify(chain,awards.NETWORK)
    known = any(b['body']['contribution']==awards.identity(data) for b in chain['blocks'])
    status = ('scripted' if data['origin']=='scripted' else
              'already credited' if known else 'duplicate' if duplicate else
              'requires independent review' if account is not None else 'not requested')
    require(account is None or not (known or duplicate), 'Duplicate Seed request')
    return dict(receipt=receipt, seeds=dict(status=status, issued=0),
                publication='local only', preview=payload, approval_id=digest(payload))


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def post(payload):
    request = Request(API, data=canonical(payload).encode('utf-8'),
                      headers={'Content-Type':'application/json'}, method='POST')
    try:
        with build_opener(NoRedirect()).open(request,timeout=20) as response:
            return response.status, loads(response.read(10001).decode())
    except HTTPError as err:
        if err.code != 409:
            raise
        return 409, loads(err.read(10001).decode())


def submit(card, approval, prior=(), account=None):
    result = review(card, prior, account)
    require(card.get('origin') in ('visitor','mixed'), 'Keep scripted controls local')
    require(result['approval_id']==approval, 'Review the exact preview before authorizing')
    require(result['receipt']['impact']['status']!='duplicate', 'Already in local history')
    status, remote = post(dict(result['preview'], consent=True))
    require(isinstance(remote,dict) and integer(remote.get('id')), 'Check Memorial before retrying')
    require(status==409 or (status==201 and remote.get('public') is True),
            'Publication unconfirmed. Check Memorial before retrying')
    number = remote['id']
    result.pop('preview')
    result.update(publication='published' if status==201 else 'existing similar body',
                  memorial_id=number, url=API+'?id='+str(number),
                  github='pending' if status==201 else 'check existing entry')
    return result


def import_page(page, ids):
    require(type(page) is dict and page.get('version')==1 and
            type(page.get('entries')) is list and len(page['entries'])<=50, 'Invalid page')
    require(ids and all(integer(i) for i in ids) and len(set(ids))==len(ids),'Select distinct IDs')
    cards = []
    for i in ids:
        rows = [row for row in page['entries'] if isinstance(row,dict) and
                integer(row.get('id')) and row['id']==i]
        require(len(rows)==1,'Missing or ambiguous Memorial ID')
        body = rows[0].get('body')
        require(type(body) is str, 'Missing card')
        if body.startswith(awards.MARK):
            cards.append(awards.extract(body)['card'])
        else:
            cards.append(memory.select(memory.collect(dict(version=1,entries=rows)),i))
    return cards


def main():
    p = argparse.ArgumentParser(description=__doc__)
    mode = p.add_mutually_exclusive_group()
    for name in ('probe','review','submit','feed','verify','remember'):
        mode.add_argument('--'+name, metavar='FILE')
    mode.add_argument('--memorial',action='store_true')
    mode.add_argument('--geometry',action='store_true')
    p.add_argument('--history',help='Prior local analysis to replay')
    p.add_argument('--select',type=int,nargs='+')
    p.add_argument('--before',type=int)
    p.add_argument('--account',help='Optional public 030 pseudonym, subject to review')
    p.add_argument('--authorize-public-post',metavar='APPROVAL_ID')
    args = p.parse_args()
    require(not args.account or args.review or args.submit,'Account requires review or submit')
    require(bool(args.submit)==bool(args.authorize_public_post),'Submit requires explicit approval')
    require(bool(args.select)==bool(args.memorial or args.feed),'Select IDs only for a feed')
    require(args.before is None or args.memorial,'Cursor requires --memorial')
    prior = replay(read(args.history)) if args.history else []
    if args.remember:
        return analyze(prior+[read(args.remember)])
    if args.verify:
        cards = replay(read(args.verify))
        return dict(verified=True, cards=len(cards))
    if args.geometry:
        from geometry031 import experiment
        return experiment()
    if args.memorial or args.feed:
        page = memory.public_page(args.before) if args.memorial else read(args.feed)
        return analyze(prior + import_page(page,args.select))
    if args.submit:
        return submit(read(args.submit),args.authorize_public_post,prior,args.account)
    if args.review:
        return review(read(args.review),prior,args.account)
    if args.probe:
        data = read(args.probe)
        return probe(data['case'] if isinstance(data,dict) and 'path' in data else data,prior)
    return analyze(prior+[read(HERE/name) for name in ('passage029.json','passage031.json')])


def replay(report):
    cards = memory.verify(report['ledger'])
    index = {digest(c):c for c in cards}
    cards = [index[k] for k in report['order']]
    regenerated = analyze(cards)
    require(canonical(report)==canonical(regenerated),'Analysis mismatch')
    return cards


if __name__ == '__main__':
    try:
        print(json.dumps(main(),ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as error:
        sys.exit(f'{error}. If posting, check the Memorial before retrying.')
