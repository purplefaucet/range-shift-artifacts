"""Same-season drone vs ground pairs, split by overlap with Hilton et al. 2026 (2023/24 season, 12 sites).
Usage: python3 -I overlap_check.py <AllCounts csv> <outdir>"""
import sys, json, numpy as np, pandas as pd
rng = np.random.default_rng(3)
d = pd.read_csv(sys.argv[1]); out = sys.argv[2]
d = d[d.common_name.isin(['adelie penguin','gentoo penguin','chinstrap penguin']) & (d.count_type=='nests') & (d.penguin_count>0)].copy()
d['meth'] = d.vantage.map({'ground':'ground','ground photo':'ground','uav':'uav'})
d['ss'] = d.site_id + '_' + d.common_name.str.split().str[0]
d['ref'] = d.reference.str.extract(r'id=""?([^" ]+)')[0]
d['y'] = np.log(d.penguin_count)
HILTON = {'DAMO','DANC','DOBE','FORT','HALF','HYDR','MIKK','NEKO','PALA','SKOT','SPIP'}  # Tetrad Islands not matched
g = d.dropna(subset=['meth']).groupby(['ss','site_id','season_starting','meth']).agg(y=('y','mean'), ref=('ref', lambda s: ';'.join(sorted(set(s))))).reset_index()
w = g.pivot_table(index=['ss','site_id','season_starting'], columns='meth', values='y').dropna().reset_index()
refs = g[g.meth=='uav'].set_index(['ss','season_starting']).ref
w['uav_ref'] = [refs.get((a,b)) for a,b in zip(w.ss, w.season_starting)]
w['lr'] = w.uav - w.ground
w['hilton'] = (w.season_starting == 2023) & w.site_id.isin(HILTON)
w.to_csv(f'{out}/uav_ground_same_season_pairs.csv', index=False)
def summ(h):
    u = h.site_id.unique(); s = h.set_index('site_id').lr
    bs = [s.loc[rng.choice(u, len(u))].mean() for _ in range(4000)]
    f = lambda x: 100*(np.exp(x)-1)
    return dict(n_pairs=len(h), n_sites=len(u), seasons=sorted(int(x) for x in h.season_starting.unique()),
                mean_pct=f(h.lr.mean()), ci=[f(np.percentile(bs,2.5)), f(np.percentile(bs,97.5))], frac_higher=float((h.lr>0).mean()))
R = {'all': summ(w), 'hilton_overlap': summ(w[w.hilton]), 'independent': summ(w[~w.hilton]),
     'independent_by_source': {k: summ(v) for k, v in w[~w.hilton].groupby(w.uav_ref.str.split(';').str[0]) if len(v) >= 5}}
json.dump(R, open(f'{out}/overlap_check.json','w'), indent=1); print(json.dumps(R, indent=1))
