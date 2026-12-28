"""Reference experiment, no external calls. Run in repository root."""
import csv
from collections import Counter
from lens003 import MODES, donor, trial
from channel003 import channel


def benchmark(directory):
    with open(directory/'paired003.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow('seed cases opportunities direct002 lens003 faithful changed losses delta'.split())
        for seed in range(2812,2822):
            batch,base,_=donor(seed,30)
            s,_=trial(batch,seed,30)
            direct=s['metrics']['direct002']['resolutions']
            assert direct==base['memory']['resolved_correctly']
            c=s['comparisons']['direct002']
            out.writerow([seed,90,s['opportunities'],direct,s['metrics']['lens003']['resolutions'],
                          s['channel'].get('faithful',0),c['changed'],c['losses'],s['delta']])
    with open(directory/'controls003.csv','w',newline='') as f:
        out=csv.writer(f)
        out.writerow('scenario disabled correct wrong pending aligned served swaps strict rejected'.split())
        for mode in MODES:
            for disabled in range(16):
                counts=Counter()
                for i in range(24):
                    symbol=i+1
                    y,rows=channel(symbol,2812+i,{disabled} if disabled else set(),mode)
                    counts['pending' if y is None else 'correct' if y==symbol else 'wrong']+=1
                    prev=False
                    for row in rows:
                        for k in ('aligned','served','strict','rejected'):
                            counts[k]+=row[k]
                        counts['swaps']+=row['swapped']!=prev
                        prev=row['swapped']
                out.writerow([mode,disabled]+[counts[k] for k in
                              'correct wrong pending aligned served swaps strict rejected'.split()])


if __name__=='__main__':
    from pathlib import Path
    import sys
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'runs/pilot003')
    folder.mkdir(parents=True,exist_ok=False)
    benchmark(folder)
