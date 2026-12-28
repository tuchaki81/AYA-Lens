from lens import run
import csv,sys
w=csv.writer(sys.stdout)
w.writerow(['seed','topology','arm','ambiguous','correct_resolutions','timeouts_all','accuracy','after_minus_before'])
for seed in range(2812,2822):
    for periodic in [True,False]:
        scores,_=run(seed,30,periodic=periodic)
        for arm in ['random','guided']:
            a=scores[arm]
            w.writerow([seed,'torus' if periodic else 'open',arm,a['ambiguous_start'],
                        a['correct_resolutions'],a['timeouts'],a['accuracy'],
                        scores['after']['accuracy']-scores['before']['accuracy']])
