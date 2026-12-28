"""Strict local wire profile; NOT RFC 8785. Content is data, never executable."""
import hashlib, json, re, time
SCHEMA='narraton/3.0-experimental'
ATTEST='narraton-attestation/1.0'
MAX_BYTES=1024*1024
OPS={'create','derive','translate','expand','summarize','correct','compose','split','migration'}
REL={'derives','supports','contradicts','corrects','synthesizes','migration'}
RESULTS={'confirmed','contradicted','indeterminate','not_applicable'}

def require(ok,msg):
    if not ok: raise ValueError(msg)

def pairs(items):
    out={}
    for k,v in items:
        require(k not in out,'duplicate JSON key'); out[k]=v
    return out

def loads(raw):
    require(len(raw.encode('utf-8'))<=MAX_BYTES,'payload too large')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite number')))

def _check(x,depth=0):
    require(depth<=32,'nesting limit')
    if x is None or type(x) is bool: return
    if type(x) is int: require(abs(x)<=2**53-1,'unsafe integer'); return
    if type(x) is str: x.encode('utf-8'); return
    if type(x) is list:
        for v in x: _check(v,depth+1)
    elif type(x) is dict:
        for k,v in x.items():
            require(type(k) is str,'nonstring key'); _check(k,depth+1); _check(v,depth+1)
    else: raise ValueError('wire profile permits integers, not floats; encode decimals as strings')

def canonical(obj):
    _check(obj)
    s=json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
    require(len(s.encode())<=MAX_BYTES,'payload too large')
    return s

def digest(obj): return hashlib.sha256(canonical(obj).encode()).hexdigest()
def envelope(body): return {'id':digest(body),'body':body}
def ishash(x): return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def nonempty(x): return isinstance(x,str) and bool(x.strip())
def fields(obj,required,optional=()):
    require(type(obj) is dict and set(required)<=set(obj)<=set(required)|set(optional),'invalid object fields')
def strings(obj,keys):
    for k in keys: require(nonempty(obj[k]),'invalid '+k)
def timestamp(s): require(isinstance(s,str) and re.fullmatch(r'[0-9]{1,25}',s) is not None,'invalid timestamp')

def validate(e):
    fields(e,('id','body')); b=e['body']; require(ishash(e['id']) and digest(b)==e['id'],'invalid digest')
    fields(b,('schema','task','agent','group','content','invariants','parents','relations','operation','seed','created_ns'),('note','legacy_id'))
    require(b['schema']==SCHEMA,'wrong schema'); strings(b,('task','agent','group')); timestamp(b['created_ns'])
    require(ishash(b['seed']),'invalid seed hash'); require(b['operation'] in OPS,'unknown operation')
    c=b['content']; fields(c,('language','modality','text','context'),('artifacts',)); strings(c,('language','modality','text','context'))
    if 'artifacts' in c: require(type(c['artifacts']) is list and all(nonempty(x) for x in c['artifacts']),'invalid artifacts')
    inv=b['invariants']; require(type(inv) is list,'invalid invariants'); seen=set()
    for i in inv:
        fields(i,('key','claim','context','polarity','critical','test','weight'),('expected','tolerance'))
        strings(i,('key','claim','context','polarity','test')); require(i['key'] not in seen,'duplicate invariant'); seen.add(i['key'])
        require(i['polarity'] in ('positive','negative'),'invalid polarity'); require(type(i['critical']) is bool,'invalid critical flag'); require(type(i['weight']) is int and 0<i['weight']<=1000000,'invalid weight')
    p=b['parents']; require(type(p) is list and all(ishash(x) for x in p) and len(p)==len(set(p)),'invalid parents')
    require(e['id'] not in p,'self parent'); require(type(b['relations']) is list,'invalid relations')
    for r in b['relations']:
        fields(r,('type','target')); require(r['type'] in REL and ishash(r['target']),'invalid relation')
    if b['operation']=='create': require(not p,'root operation has parents')
    elif b['operation']!='migration': require(bool(p),'operation requires parents')
    if b['operation']=='compose': require(len(p)>=2,'compose needs two parents')
    if b['operation']=='correct': require(nonempty(b.get('note')),'correction requires explanation')
    if b['operation']=='migration': require(ishash(b.get('legacy_id')) and {'type':'migration','target':b['legacy_id']} in b['relations'],'migration requires legacy link')
    else: require('legacy_id' not in b and all(r['type']!='migration' for r in b['relations']),'unexpected migration link')
    return e

def make(content,task,agent,group,seed,invariants=None,parents=None,relations=None,operation='create',note=None,legacy_id=None,created_ns=None):
    b=dict(schema=SCHEMA,task=task,agent=agent,group=group,content=content,invariants=[] if invariants is None else invariants,parents=sorted(parents or []),relations=relations or [],operation=operation,seed=seed,created_ns=str(time.time_ns()) if created_ns is None else created_ns)
    if note is not None: b['note']=note
    if legacy_id is not None: b['legacy_id']=legacy_id
    return validate(envelope(b))

def validate_attestation(e):
    fields(e,('id','body')); b=e['body']; require(ishash(e['id']) and digest(b)==e['id'],'invalid attestation digest')
    fields(b,('schema','target_id','reference_id','evaluator','evaluator_version','metric_profile','inputs_digest','claim_results','created_ns'))
    require(b['schema']==ATTEST,'wrong attestation schema'); strings(b,('evaluator','evaluator_version','metric_profile')); timestamp(b['created_ns'])
    require(all(ishash(b[k]) for k in ('target_id','reference_id','inputs_digest')),'invalid input hash')
    require(type(b['claim_results']) is list,'invalid claim results'); seen=set()
    for r in b['claim_results']:
        fields(r,('key','result','source','rule','context')); strings(r,('key','source','rule','context')); require(r['result'] in RESULTS and r['key'] not in seen,'invalid or duplicate result'); seen.add(r['key'])
    return e

def make_attestation(target,reference,evaluator,results,version='1',profile='manual-evidence/1'):
    b=dict(schema=ATTEST,target_id=target['id'],reference_id=reference['id'],evaluator=evaluator,evaluator_version=version,metric_profile=profile,inputs_digest=digest([target['id'],reference['id']]),claim_results=results,created_ns=str(time.time_ns()))
    return validate_attestation(envelope(b))

def legacy_digest(body):
    # Exactly the v1 Python canonicalizer, including its float representation.
    return hashlib.sha256(json.dumps(body,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()).hexdigest()

def validate_legacy(e):
    fields(e,('id','body')); b=e['body']; fields(b,('schema','task','agent','group','content','parents','seed','metrics','created_ns'))
    require(b['schema']=='narraton/1.0' and ishash(e['id']) and legacy_digest(b)==e['id'],'bad legacy digest/schema'); strings(b,('task','agent','group','content')); require(ishash(b['seed']),'invalid legacy seed'); require(type(b['parents']) is list and all(ishash(x) for x in b['parents']),'invalid legacy parents'); require(type(b['metrics']) is dict and type(b['created_ns']) is int,'invalid legacy fields'); return e
