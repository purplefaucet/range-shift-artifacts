# Formal comparison: herp width change, mixed-source (main) vs museum-specimens-only, edge = 3 cells.
# usage: compare_herps.py sens_species.pkl out.json
import pickle, json, sys, numpy as np, pandas as pd
from scipy import stats
rng=np.random.default_rng(7)
per=pickle.load(open(sys.argv[1],'rb'))
out={}
for mode in ['3','1','5','10','p']:
    k=[x for x in per if x.endswith('_'+mode)]
    if f'all_{mode}' not in per or f'museum_{mode}' not in per: continue
    a=per[f'all_{mode}'].matched_width.dropna()*111; m=per[f'museum_{mode}'].matched_width.dropna()*111
    # unpaired: bootstrap the difference in mean width change (museum minus main)
    bs=[rng.choice(m.values,len(m)).mean()-rng.choice(a.values,len(a)).mean() for _ in range(10000)]
    r={'main_n':len(a),'main_mean':round(a.mean(),1),'museum_n':len(m),'museum_mean':round(m.mean(),1),
       'diff_museum_minus_main':round(m.mean()-a.mean(),1),'diff_ci':[round(np.percentile(bs,2.5),1),round(np.percentile(bs,97.5),1)],
       'p_two_sided':round(2*min(np.mean(np.array(bs)<=0),np.mean(np.array(bs)>=0)),4),
       'mannwhitney_p':float(f"{stats.mannwhitneyu(a,m).pvalue:.3g}")}
    # paired: same species in both analyses
    sh=a.index.intersection(m.index)
    if len(sh)>=5:
        dd=(m[sh]-a[sh])
        bp=[rng.choice(dd.values,len(dd)).mean() for _ in range(10000)]
        r.update({'paired_n':len(sh),'paired_main_mean':round(a[sh].mean(),1),'paired_museum_mean':round(m[sh].mean(),1),
                  'paired_diff':round(dd.mean(),1),'paired_ci':[round(np.percentile(bp,2.5),1),round(np.percentile(bp,97.5),1)],
                  'paired_wilcoxon_p':float(f"{stats.wilcoxon(dd.values).pvalue:.3g}")})
    out[mode]=r; print(mode,json.dumps(r),flush=True)
json.dump(out,open(sys.argv[2],'w'),indent=1)
