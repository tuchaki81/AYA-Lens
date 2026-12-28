"""Paired controls and delivery failures. Prints aggregate CSV only."""
import csv
import sys
from lens004 import run, summary, POLICIES


def pilot(out):
    writer=None
    for mode in POLICIES:
        for arm in 'ABCD':
            rows=[]
            for seed in range(41001,41011):
                rows.extend(run(arm,seed,24,[mode,mode]))
            data=dict(policy=mode,arm=arm,scenario='mixed' if arm=='D' else '-',**summary(rows))
            if writer is None:
                writer=csv.DictWriter(out,fieldnames=data.keys(),lineterminator='\n')
                writer.writeheader()
            writer.writerow(data)
    for scenario in ('phase_loss','coherent_error'):
        rows=[]
        for seed in range(41001,41011):
            rows.extend(run('D',seed,24,['open','open'],scenario))
        writer.writerow(dict(policy='open',arm='D',scenario=scenario,**summary(rows)))


if __name__=='__main__':
    pilot(sys.stdout)
