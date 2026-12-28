"""Metrics only: no factual decision and no physical interpretation."""
import math, statistics
from collections import Counter

def finite(x):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x): raise ValueError('nonfinite or nonnumeric input')
    return x

def unit(x):
    if not 0<=finite(x)<=1: raise ValueError('expected [0,1]')
    return x

def distance(a,b):
    if not a or len(a)!=len(b): raise ValueError('invalid vector dimensions')
    a=[finite(x) for x in a]; b=[finite(x) for x in b]; na=math.hypot(*a); nb=math.hypot(*b)
    if not na or not nb or not math.isfinite(na) or not math.isfinite(nb): raise ValueError('invalid norm')
    return (1-max(-1,min(1,math.fsum((x/na)*(y/nb) for x,y in zip(a,b)))))/2

def affinity(d,p=12):
    unit(d)
    if finite(p)<=0: raise ValueError('p must be positive')
    return (1-d)**p

def log_k(d,h,beta_h=.01,mu_d=4.1,sigma_d=.2):
    unit(d); unit(h)
    if finite(beta_h)<0 or finite(mu_d)<0 or finite(sigma_d)<=0: raise ValueError('invalid K parameters')
    # Avoid overflow in square and log; -inf is an explicit underflow limit.
    ratio=d/sigma_d
    lor=2*math.log(math.hypot(1,mu_d*d))
    return -beta_h*h-.5*ratio*ratio-lor

def coupling(d,h,**kw): return math.exp(log_k(d,h,**kw))
def entropy(labels,taxonomy):
    if len(taxonomy)<2 or len(set(taxonomy))!=len(taxonomy): raise ValueError('fixed unique taxonomy required')
    if any(x not in taxonomy for x in labels): raise ValueError('unknown label')
    if not labels: return None
    return max(0,min(1,-sum((v/len(labels))*math.log(v/len(labels)) for v in Counter(labels).values())/math.log(len(taxonomy))))

def textual_entropy(text):
    if not text:return None
    return -sum((v/len(text))*math.log2(v/len(text)) for v in Counter(text).values())

def textual_icoer(text,resonance,beta_t=.01,mu_t=4.1,sigma_t=.2):
    unit(resonance); s=textual_entropy(text)
    if finite(beta_t)<0 or finite(mu_t)<0 or finite(sigma_t)<=0: raise ValueError('invalid textual profile')
    if s is None: return None
    ratio=(s-mu_t)/sigma_t
    return math.exp(-.5*ratio*ratio-beta_t*s)*resonance

def summary(values):
    if not values: return None
    v=sorted(values); n=len(v); idx=.1*(n-1); lo=int(idx); q=v[lo]+(idx-lo)*(v[min(lo+1,n-1)]-v[lo])
    return dict(count=n,mean=statistics.fmean(v),minimum=v[0],maximum=v[-1],p10=q,median=statistics.median(v),std=statistics.pstdev(v))

def aggregate(distances,h=None,p=12,**kw):
    affinity(0,p)
    if h is not None: log_k(0,h,**kw)
    ds=list(distances); a=[affinity(d,p) for d in ds]; ks=None if h is None else [coupling(d,h,**kw) for d in ds]; c=summary(a); de=None if c is None else 1-c['mean']**(1/p)
    return dict(profile='angular-k-ref/1',p=p,parameters=dict(beta_h=kw.get('beta_h',.01),mu_d=kw.get('mu_d',4.1),sigma_d=kw.get('sigma_d',.2)),h=h,pairs=[dict(distance=d,affinity=a[i],k=None if ks is None else ks[i]) for i,d in enumerate(ds)],distance=summary(ds),affinity=c,k=summary(ks or []),effective_distance_diagnostic=de,k_at_effective_diagnostic=None if de is None or h is None else coupling(de,h,**kw))

def q_ref(c=None,t=None,h=None,r=None):
    values={'C':c,'T':t,'agreement':None if h is None else 1-unit(h),'R':r}; weights={'C':.45,'T':.20,'agreement':.15,'R':.20}; mask=[k for k,v in values.items() if v is not None]; den=sum(weights[k] for k in mask)
    return {'q':None if not mask else sum(weights[k]*unit(values[k]) for k in mask)/den,'mask':mask}

def compare_network(records,embedding_profile,h=None,p=12,**kw):
    """Input embeddings are supplied externally; never infer independence from group names."""
    if not isinstance(embedding_profile,str) or not embedding_profile.strip(): raise ValueError('embedding profile required')
    ids=set(); pairs=[]; ds=[]
    for r in records:
        if not all(isinstance(r[k],str) and r[k] for k in ('id','group','profile')) or r['profile']!=embedding_profile or r['id'] in ids: raise ValueError('duplicate record or incompatible embedding profile')
        ids.add(r['id']); distance(r['vector'],r['vector'])
    for i,a in enumerate(records):
        for b in records[i+1:]:
            if a['group']==b['group']: continue
            d=distance(a['vector'],b['vector']); ds.append(d); pairs.append(dict(left=a['id'],right=b['id'],groups=[a['group'],b['group']]))
    result=aggregate(ds,h,p,**kw)
    for row,info in zip(result['pairs'],pairs): row.update(info)
    result.update(embedding_profile=embedding_profile,group_count=len({r['group'] for r in records}),record_count=len(records),aggregation='all cross-group pairs, equally weighted; groups do not prove independence')
    return result
