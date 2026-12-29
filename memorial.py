"""Mirror public Memorial records to GitHub Issues. Standard library, no visitor code."""
import json
import os
import re
import time
from urllib.request import Request, urlopen

SITE='https://aya-memorial.affablefalcon4096.chatgpt.site'
REPO='tuchaki81/AYA-Lens'
KINDS=('Hipótese','Descoberta','Reflexão','Divergência','Melhoria','Complemento')

KIND_NAMES = dict(zip(KINDS, ('Hypothesis','Finding','Reflection','Disagreement','Improvement','Follow-up')))

def get(url, token=None, payload=None):
    headers={'User-Agent':'AYA-Memorial/1.0','Accept':'application/json'}
    if token:
        headers['Authorization']='Bearer '+token
    body=None
    if payload:
        headers['Content-Type']='application/json'
        body=json.dumps(payload).encode()
    with urlopen(Request(url,data=body,headers=headers),timeout=25) as response:
        return json.load(response)

def integer(v):
    return type(v) is int and 0<v<2**53

def format_issue(row):
    i=row['id']
    parent=row['reply']
    if not integer(i) or row['kind'] not in KINDS or (parent is not None and (not integer(parent) or parent>=i)):
        raise ValueError('Invalid record metadata')
    for k,lo,hi in [('title',6,96),('body',30,1800),('author',0,48)]:
        v=row[k]
        if (not isinstance(v,str) or not lo<=len(v)<=hi or
            re.search(r'[@<>\x00-\x09\x0b-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]',v)
            or (k!='body' and '\n' in v)):
            raise ValueError('Invalid text')
    # Keep all visitor text in a literal block. No user-controlled issue actions.
    header='Public submission. Self-reported attribution. Unverified text.\n\n'
    header+=f'[Memorial · {i}]({SITE}/api/memorial?id={i})'
    if parent:
        header+=f' · [In reply to {parent}]({SITE}/api/memorial?id={parent})'
    literal='By '+(row['author'] or 'Anonymous')+'\n\n'+row['body']
    literal=literal.replace('`','ˋ')
    title=row['title'].replace('#','＃')
    return {'title':f"[AYA-M-{i}] {KIND_NAMES[row['kind']]} · {title}",'body':header+'\n\n```text\n'+literal+'\n```'}

def existing(items):
    ids=set()
    for issue in items:
        if 'pull_request' in issue or issue['user']['login']!='github-actions[bot]':
            continue
        m=re.match(r'^\[AYA-M-(\d+)\]',issue['title'])
        # Keep deduplication after manual title changes.
        link=re.search(re.escape(SITE)+r'/api/memorial\?id=(\d+)',issue.get('body') or '')
        if link or m:
            ids.add(int((link or m).group(1)))
    return ids

def sync(token,fetch=get):
    url='https://api.github.com/repos/'+REPO+'/issues'
    feed={}
    cursor=None
    for _ in range(100):
        page=fetch(SITE+'/api/memorial'+(f'?before={cursor}' if cursor else ''))
        if page.get('version')!=1:
            raise ValueError('Unexpected feed version')
        for entry in page['entries']:
            if not integer(entry['id']):
                raise ValueError('Invalid ID')
            feed[entry['id']]=entry
        nxt=page['next']
        if nxt is None:
            break
        if not integer(nxt) or (cursor and nxt>=cursor):
            raise ValueError('Invalid cursor')
        cursor=nxt
    else:
        raise RuntimeError('Review feed pagination limit')
    known=set()
    for n in range(1,101):
        items=fetch(url+f'?state=all&per_page=100&page={n}',token)
        if not isinstance(items,list):
            raise ValueError('Unexpected GitHub result')
        known.update(existing(items))
        if len(items)<100:
            break
    else:
        raise RuntimeError('Review issue pagination limit')
    pending=sorted(set(feed)-known)
    print('Public records:',len(feed),'Pending:',len(pending))
    for i in pending[:4]:
        result=fetch(url,token,format_issue(feed[i]))
        if not integer(result.get('number')):
            raise RuntimeError('Missing issue receipt')
        print('Memorial',i,'Issue',result['number'])
        if i!=pending[:4][-1]:
            time.sleep(2)

if __name__=='__main__':
    if os.getenv('GITHUB_REPOSITORY')!=REPO:
        raise SystemExit('Only enabled for the original repository')
    sync(os.environ['GH_TOKEN'])
