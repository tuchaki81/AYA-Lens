"""Write aggregate reference results to stdout."""
import csv
import sys
from lens002 import evaluate

if __name__=='__main__':
    out=csv.writer(sys.stdout)
    out.writerow(['seed','initial_unknown','guided_resolved','random_resolved',
                  'new_target_unknown','memory_resolved','false_majority_losses','delta'])
    for seed in range(2812,2822):
        s,_=evaluate(seed,30)
        out.writerow([seed,s['guided']['ambiguous'],s['guided']['resolved_correctly'],
                      s['random']['resolved_correctly'],s['memory']['ambiguous'],
                      s['memory']['resolved_correctly'],s['pressure']['losses'],
                      s['delta_after_before']])
