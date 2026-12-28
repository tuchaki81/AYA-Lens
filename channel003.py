"""Controlled noisy channel. Policy receives observations, never the cube or answer key."""
import random
from collections import Counter
from geometry003 import (repair, relabel, EA, EB, completions, MAP, CYCLES, MOD, markers, infer,
                         review, encode, decode, distances)


def fuse(old,vals):
    available = [v for v in vals if v is not None]
    if not available:
        return old
    v,n = Counter(available).most_common(1)[0]
    return v if n>=2 or len(available)==1 else old


def policy(old,fresh,prev,strict):
    counts = Counter(fresh.values())
    proposals = Counter({v:n for v,n in counts.items() if v!=old})
    if not proposals:
        return old
    v,n = proposals.most_common(1)[0]
    if list(proposals.values()).count(n)>1:
        return old
    repeat = any(a!=b and x==y==v for a,x in prev.items() for b,y in fresh.items())
    if strict:
        return v if (n>=2 and n>1+counts[old]) or (repeat and n>counts[old]) else old
    return v if n>=2 or repeat else old


def align(a,raw,c,marks,prev,off):
    # Marker ambiguity can be resolved by values for the mirror, not for phase.
    states = infer(*marks) if 14 not in off else [(f,0) for f in range(3)]
    fs = {f for f,k in states}
    if 1 in off:
        return None,0,0
    if not fs:
        return None,None,0
    if 13 in off:
        fs = fs & {0}
    scores = []
    for f in sorted(fs):
        m = MAP[f]

        candidate = [raw[2*j+h] for j in m for h in range(2)]
        s = sum(1 if x==y else -1 for v in (a,c) for x,y in zip(v,candidate)
                if x is not None and y is not None)
        scores.append((s+2*(prev==f),f,candidate))
    if not scores:
        return None,None,0
    scores.sort(reverse=True)
    best,f,values = scores[0]
    if len(scores)>1 and (best<2 or best-scores[1][0]<3):
        return None,None,0
    phases = {k for j,k in states if j==f}
    if len(phases)!=1:
        return None,f,None
    return values,f,next(iter(phases))


def channel(symbol,seed,off=(),scenario='mixed',rounds=6):
    """Transport a synthetic edge symbol 1..56 as twelve additive shares."""
    if not 1<=symbol<=56:
        raise ValueError('invalid symbol')
    rng = random.Random(seed)
    shares = [rng.randrange(MOD) for _ in range(11)]
    shares.append((symbol-sum(shares))%MOD)
    good = tuple(shares)
    bad = tuple([(shares[0]+(1 if symbol%2 else -1))%MOD]+shares[1:])
    old = left = right = None
    prev = {}
    prev_f = None
    swap = False
    last = -99
    trace = []
    for t in range(rounds):
        r = random.Random(seed*1000+t)
        f,k = r.randrange(3),t%6
        marks = markers(f,k)
        if t%3==1 and scenario!='clean':
            marks = ([None]*6,[None]*6,None)
        if scenario=='phase_loss':
            marks = (*marks[:2],None)
        # Split complementary erasures. C is a separate observation.
        a,b,c = [[None if r.random()<.26 else v for v in good] for _ in range(3)]
        if scenario=='clean':
            a,b,c = [list(good) for _ in range(3)]
        elif scenario in ('split','phase_loss','cuts'):
            a,b,c = list(good[:6])+[None]*6,[None]*6+list(good[6:]),[None]*12
        elif scenario in ('mixed','review'):
            for j in r.sample(range(6),2 if scenario=='review' else 3):
                h=2*j
                a[h]=(good[h]+1)%MOD
                b[h]=good[h]
                c[h]=None
        # Each ring rotates by pairs. The two poles disambiguate half-turns.
        spun = b[-2*k:]+b[:-2*k]
        signal = [spun[2*j+h] for j in MAP[f] for h in range(2)]
        calibration = list(range(6))
        random.Random(seed*33+t).shuffle(calibration)
        received = [None]*12
        for j,u in enumerate(calibration):
            received[2*u:2*u+2] = signal[2*j:2*j+2]
        edges = sorted(relabel(EB,calibration+[6,7]))
        if 15 in off:
            raw = received
        else:
            local = sorted(EA)
            if scenario=='cuts':
                random.Random(seed*73+t).shuffle(local)
                random.Random(seed*97+t).shuffle(edges)
            cuts=2 if scenario=='cuts' else 1
            unique=len(completions(frozenset(local[cuts:])))==1
            raw = repair(received,calibration,edges[cuts:]) if unique else [None]*12
        aa = a[-2*k:]+a[:-2*k]
        cc = c[-2*k:]+c[:-2*k]
        aligned,known_f,phase = align(aa,raw,cc,marks,prev_f,off)
        if known_f is not None:
            prev_f=known_f
        b = (aligned[2*phase:]+aligned[:2*phase]) if aligned else [None]*12
        if 12 in off:
            b = [None]*12
        disputes = {i//2 for i,(x,y) in enumerate(zip(a,b))
                    if x is not None and y is not None and x!=y}
        served,ready = review(known_f or 0,disputes,off)
        if 2 in off:
            served=set()
        # Extra measurement, only where a reviewer had capacity. Not an oracle.
        aux = [v if r.random()<.98 else (v+1)%MOD for v in good]
        obs = tuple(fuse(None if old is None else old[i],
                         (a[i],b[i],c[i] if i//2 not in served else aux[i]))
                    for i in range(12))
        if None in obs:
            obs=None
        layers = [obs,good,bad if t%3==0 else good,old,old]
        origins = ['AB','C','D','echo','echo']
        versions = [t,t,t,t-1,t-1]
        if scenario=='review':
            layers=[obs,good,None,old,old]
        if scenario=='transition':
            # Shadow copies first, then two independent updates against a stale source.
            layers = [bad,bad,bad,old,old] if t<2 else [good,good,bad,old,old]
        if scenario=='clean':
            layers[:3]=[good]*3
        if scenario in ('split','phase_loss','cuts'):
            layers[:3]=[obs,None,None]
        if scenario=='copies':
            layers=[good,good,bad,bad,bad]
            origins=['AB','C','D','D','D']
            versions=[t]*5
        if scenario=='stale':
            layers=[good,good,bad,bad,bad]
            origins=['AB','C','D','E','F']
            versions=[t,t,t-1,t-1,t-1]
        if scenario=='coherent_error':
            layers=[bad]*5
            origins=list('ABCDE')
            versions=[t]*5
        if 9 in off:
            layers=[None if name=='echo' else val for val,name in zip(layers,origins)]
        votes={}
        rejected=0
        seen_echo=False
        for j,(value,name,version) in enumerate(zip(layers,origins,versions)):
            if value is None:
                continue
            y=encode(value)
            noise=random.Random(100000*seed+10*t+j)
            if scenario not in ('clean','cycle'):
                for u in noise.sample(range(62),2):
                    y[u]=(y[u]+1)%MOD
            if scenario=='cycle':
                for u in CYCLES[(t+j)%10]:
                    y[u]=(y[u]+1)%MOD
            if 6 in off:
                z=tuple(y[20:32])
            elif 7 in off:
                # Detection only. Without the correction policy, reject syndromes.
                z=tuple(y[20:32]) if encode(y[20:32])==y else None
            else:
                z=decode(y,cycles=5 not in off)
            if z is None:
                rejected+=1
                continue
            # Route from W1 at scale 3 to the same face at scales 3..7.
            if distances(3*62+20).get((3+j)*62+20,999)>6:
                continue
            if name=='echo' and t%4!=3:
                seen_echo=True
                continue
            if name!='echo' and version!=t and 8 not in off:
                continue
            source=name if 8 not in off else str(j)
            if name=='echo':
                source='unknown'+str(j)
            if source in votes and votes[source]!=z:
                votes[source]=None
            else:
                votes[source]=z
        fresh={u:v for u,v in votes.items() if v is not None}
        if seen_echo:
            last=t
        strict=(t-last<(1 if 10 in off else 3))
        if scenario in ('split','phase_loss','cuts'):
            old=fresh.get('AB',fresh.get('0'))
        elif 8 in off:
            # Control without provenance or freshness: strict majority of available copies.
            counts=Counter(fresh.values())
            old=next((v for v,n in counts.items() if 2*n>len(fresh)),old)
        else:
            left=policy(left,fresh,prev,strict if not swap else False)
            right=policy(right,fresh,prev,False if not swap else strict)
            diff=sum((v==left)-(v==right) for v in fresh.values())
            old=left if left==right or diff>0 else right if diff<0 else old
            if left!=right and 11 not in off:
                swap=not swap
        prev=fresh if 9 not in off else {}
        trace.append(dict(round=t,mirror=known_f,phase=phase,aligned=aligned is not None,
                          mirror_ok=known_f==f,phase_ok=phase==k,disputes=len(disputes),
                          served=len(served),observer_vertices=len(ready),rejected=rejected,
                          sources=len(fresh),strict=strict,swapped=swap,
                          state='pending' if old is None else 'correct' if old==good else 'wrong'))
    return (sum(old)%MOD if old is not None else None),trace
