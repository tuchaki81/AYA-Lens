"""AYA Testnet 030. Reviewed, non-transferable contribution points. Offline by default."""
import argparse
from collections import Counter
import json
import re
import secrets
import string
import unicodedata

import lens029 as memory
from lens026 import HERE, read, visit
from protocol002 import canonical, digest, loads, require

UNIT = 100_000_000
REWARDS = dict(visit=1, integral=9, question=27, relation=81, counterexample=243,
               recovery=729, improvement=2187, discovery=6561)
NETWORK = 'aya-testnet-030'
DEMO = 'aya-demo-030'
PUBLIC = HERE/'chain030.json'
MARK = 'AYA030 '


def label():
    return 'seed-' + ''.join(secrets.choice(string.ascii_lowercase) for _ in range(16))


def request(account, card):
    require(type(account) is str and re.fullmatch('seed-[a-z]{16}',account),'Invalid public label')
    return dict(account=account,card=memory.card(card),opt_in=True)


def draft(account,card):
    body = MARK + canonical(request(account,card))
    require(len(body.encode('utf-16-le'))<=3600,'Shorten the card for the Memorial')
    data = dict(kind='Reflexão',title='AYA Testnet contribution',body=body,
                author='',reply=None,consent=False)
    memory.format_issue(dict(data,id=1))
    return data


def parse_request(data):
    require(type(data) is dict and set(data)=={'account','card','opt_in'}
            and data['opt_in'] is True,'Explicit opt-in required')
    return request(data['account'],data['card'])


def extract(body):
    require(type(body) is str and body.startswith(MARK),'Expected an AYA030 line')
    return parse_request(loads(body[len(MARK):]))


def reference(value,demo):
    require(type(value) is str and re.fullmatch(
        r'D-[1-9][0-9]{0,8}' if demo else r'[MG]-[1-9][0-9]{0,8}',value),
        'Invalid public reference')
    return value


def identity(card):
    # A new alias or rewording cannot mint the same normalized case again.
    if 'case' in card:
        return digest(card['case'])
    text = unicodedata.normalize('NFKC',card['question']).casefold()
    key = ''.join(ch for ch in text if ch.isalnum())
    require(key,'Write a question in words')
    return digest(key)


def build(entries,network=NETWORK):
    require(network in (NETWORK,DEMO) and type(entries) is list and len(entries)<=32,
            'Invalid network or pilot limit exceeded')
    demo = network==DEMO
    genesis = dict(network=network,unit=UNIT,rewards=REWARDS.copy(),
                   baseline=read(HERE/'return028.json')[-1]['id'],issued=0)
    tip = digest(genesis)
    seen, refs, reviews, cards, blocks = set(), set(), set(), [], []
    balances, reputation = Counter(), Counter()
    for item in entries:
        require(type(item) is dict and set(item)=={'request','source','review','tier'},
                'Invalid decision')
        req = parse_request(item['request'])
        card = req['card']
        source = reference(item['source'],demo)
        review = reference(item['review'],demo)
        require(demo or review.startswith('G-'),'A GitHub review is required')
        require(source!=review and source not in refs|reviews and review not in refs|reviews,
                'Reference already used')
        require(demo or card['origin']!='scripted','Controls belong in the demo')
        tier = item['tier']
        require(tier in REWARDS,'Unknown tier')
        key = identity(card)
        require(key not in seen,'Duplicate contribution')
        seen.add(key)
        refs.add(source)
        reviews.add(review)
        if tier=='integral':
            require(26 in card['path'] and 'case' in card,'Integral visit needs a Lens 026 case')
        if tier in ('relation','discovery'):
            require('relation' in card and 'case' in card,'A reproducible relation is required')
        if tier=='counterexample':
            require('disagreement' in card and 'case' in card,'Supply a counterexample')
        if tier in ('recovery','improvement'):
            require('proposal' in card,'Supply a method')
        cards.append(card)
    book = memory.ledger(cards)
    for height,(item,card,row) in enumerate(zip(entries,cards,book['records']),1):
        tier = item['tier']
        who = item['request']['account']
        amount = REWARDS[tier]
        replay = None
        if 'case' in card:
            trace = visit(card['case'])
            replay = dict(steps=len(trace['steps']),query=trace['diagnostic']['plan']['query'],
                          icoer=trace['steps'][24]['output']['icoer'])
            require(replay['steps']==25,'Incomplete integral replay')
        balances[who] += amount
        reputation[who] += 1
        body = dict(height=height,parent=tip,contribution=identity(card),
                    decision=dict(item,request=request(who,card)),seeds=amount,
                    narraton=row['narraton']['id'],impact=row['impact'],replay=replay)
        tip = digest(json.dumps(body,sort_keys=True,allow_nan=False))
        blocks.append(dict(id=tip,body=body))
    total = sum(balances.values())
    return dict(genesis=genesis,blocks=blocks,tip=tip,issued_seeds=total,
                aya=f'{total//UNIT}.{total%UNIT:08d}',balances=dict(balances),
                accepted_counts=dict(reputation),compatible=len(book['compatible']))


def verify(chain,expected=None):
    network = chain['genesis']['network']
    require(expected is None or network==expected,'Wrong network')
    entries = [b['body']['decision'] for b in chain['blocks']]
    rebuilt = build(entries,network)
    require(json.dumps(rebuilt,sort_keys=True)==json.dumps(chain,sort_keys=True),
            'Replay mismatch')
    return entries


def append(chain,entry):
    return build(verify(chain,NETWORK)+[entry])


def demo():
    account = 'seed-abcdefghijklmnop'
    cards = [dict(origin='scripted',path=[29],question='Can a passage be replayed?'),
             dict(origin='scripted',path=[26],question='Which query comes next?',
                  case=read(HERE/'visit026.json')),read(HERE/'passage029.json')]
    return build([dict(request=request(account,card),source=f'D-{i}',review=f'D-{i+3}',tier=t)
                  for i,(card,t) in enumerate(zip(cards,['visit','integral','relation']),1)],DEMO)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    modes = p.add_mutually_exclusive_group()
    modes.add_argument('--account',action='store_true')
    modes.add_argument('--demo',action='store_true')
    modes.add_argument('--verify',metavar='CHAIN')
    modes.add_argument('--draft',nargs=2,metavar=('LABEL','CARD'))
    modes.add_argument('--extract',metavar='LINE_FILE')
    modes.add_argument('--append',metavar='DECISION')
    p.add_argument('--previous',metavar='CHAIN')
    a = p.parse_args()
    try:
        require(not a.previous or a.append,'Use --previous with --append')
        if a.account:
            print(label())
            return
        if a.demo:
            out = demo()
        elif a.draft:
            out = draft(a.draft[0],read(a.draft[1]))
        elif a.extract:
            from pathlib import Path
            out = extract(Path(a.extract).read_text(encoding='utf-8').strip())
        elif a.append:
            out = append(read(a.previous or PUBLIC),read(a.append))
        else:
            chain = read(a.verify or PUBLIC)
            verify(chain,None if a.verify else NETWORK)
            out = dict(verified=True,network=chain['genesis']['network'],height=len(chain['blocks']),
                       **{k:v for k,v in chain.items() if k not in ('blocks','genesis')})
        print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
    except (KeyError,TypeError,ValueError,OSError,IndexError,RecursionError) as e:
        p.error(str(e))


if __name__=='__main__':
    main()
