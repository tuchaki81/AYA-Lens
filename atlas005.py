"""Compile reproducible synthetic challenges for the public 005 instance."""
import json
from pathlib import Path
from lens004 import cases, deliver


def atlas():
    result={}
    for seed in range(72671,72799):
        pair=list(cases(seed,1+(seed-72671)%3))[-1]
        entry=[]
        for j,(obs,target) in enumerate(pair):
            passed=[]
            for edge in obs:
                got,status=deliver('D',edge,seed*100000+j,'mixed',())
                if got==edge and status=='faithful':
                    passed.append(edge)
            entry.append(dict(observed=obs,target=target,passed=passed))
        result[str(seed)]=entry
    return result


if __name__=='__main__':
    print(json.dumps(atlas(),separators=(',',':')))
