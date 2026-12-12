"""Survey-method and timing effects in MAPPPD Pygoscelis nest counts.
Usage: python3 -I analyze.py <AllCounts csv> <outdir>"""
import sys, json, numpy as np, pandas as pd
import statsmodels.formula.api as smf
rng = np.random.default_rng(1)
d = pd.read_csv(sys.argv[1]); out = sys.argv[2]
R = {}
d = d[d.common_name.isin(['adelie penguin','gentoo penguin','chinstrap penguin'])
      & (d.count_type=='nests') & (d.penguin_count>0)].copy()
vm = {'ground':'ground','ground photo':'ground','uav':'uav','aerial':'aerial','aerial photo':'aerial',
      'vhr':'vhr','offshore vessel':'vessel'}
d['meth'] = d.vantage.map(vm)          # landsat/sentinel/NA dropped from method analyses
d['sp'] = d.common_name.str.split().str[0]
d['ss'] = d.site_id + '_' + d.sp
d['y'] = np.log(d.penguin_count)
# day of season from 1 Oct
ok = d.month.notna() & d.day.notna()
yr = np.where(d.month >= 7, d.season_starting, d.season_starting + 1)
dt = pd.to_datetime(dict(year=np.where(ok, yr, 2000), month=d.month.fillna(1).astype(int),
                         day=d.day.fillna(1).astype(int)), errors='coerce')
d['doy'] = np.where(ok, (dt - pd.to_datetime(d.season_starting.astype(str) + '-10-01')).dt.days, np.nan)
R['n_nest_counts'] = len(d); R['n_site_species'] = d.ss.nunique()
R['method_counts'] = d.meth.fillna('other/NA').value_counts().to_dict()
d['dec'] = (d.season_starting // 10) * 10
comp = pd.crosstab(d.dec, d.meth.fillna('other'), normalize='index').round(3)
comp.to_csv(f'{out}/method_mix_by_decade.csv'); print(comp)

# collapse to one value per site-species-season-method (mean log)
m = d.dropna(subset=['meth']).groupby(['ss','sp','season_starting','meth'], as_index=False).agg(
    y=('y','mean'), doy=('doy','mean'), acc=('accuracy','min'))

# 1) near-season pairs: method X vs ground, gap 0-2 seasons; null = ground vs ground same gaps
pairs = []
for ss, g in m.groupby('ss'):
    gr = g[g.meth=='ground']
    for _, a in g.iterrows():
        for _, b in gr.iterrows():
            gap = abs(a.season_starting - b.season_starting)
            if gap > 2: continue
            if a.meth == 'ground' and a.season_starting >= b.season_starting: continue  # each gg pair once
            pairs.append(dict(ss=ss, sp=g.sp.iloc[0], meth=a.meth, gap=gap, lr=a.y - b.y,
                              site=ss.split('_')[0]))
P = pd.DataFrame(pairs)
P.to_csv(f'{out}/near_season_pairs.csv', index=False)
def boot_med(x, cl, B=4000):
    # cluster bootstrap over sites of the mean log-ratio
    s = pd.Series(x.values, index=cl.values); u = s.index.unique()
    bs = [s.loc[rng.choice(u, len(u))].mean() for _ in range(B)]
    return float(s.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))
pr = {}
for meth, g in P.groupby('meth'):
    for gap in ['same', 'le2']:
        h = g[g.gap == 0] if gap == 'same' else g
        if len(h) < 5: continue
        mu, lo, hi = boot_med(h.lr, h.site)
        pr[f'{meth}_{gap}'] = dict(n_pairs=len(h), n_sites=h.site.nunique(), mean_logratio=mu, ci=[lo, hi],
                                   pct=100*(np.exp(mu)-1), sd=float(h.lr.std()),
                                   median=float(h.lr.median()), frac_pos=float((h.lr > 0).mean()))
R['pairs_vs_ground'] = pr
print(json.dumps(pr, indent=1))

# 2) fixed-effects model: site-species intercept + site-species slope + method offsets (ground ref)
mm = m.copy(); mm['t'] = (mm.season_starting - 2000) / 10
cnt = mm.groupby('ss').size(); mm = mm[mm.ss.isin(cnt[cnt >= 3].index)]
f = smf.ols('y ~ C(ss) + C(ss):t + C(meth, Treatment("ground"))', data=mm).fit(
    cov_type='cluster', cov_kwds={'groups': pd.factorize(mm.ss.str.split('_').str[0])[0]})
fe = {k.split('[T.')[1].rstrip(']'): dict(coef=float(f.params[k]), ci=[float(x) for x in f.conf_int().loc[k]],
      pct=100*(np.exp(f.params[k]) - 1)) for k in f.params.index if k.startswith('C(meth')}
multi = mm.groupby('ss').meth.nunique()
R['fe_model'] = dict(n=int(f.nobs), n_ss=int(mm.ss.nunique()), n_ss_multimethod=int((multi > 1).sum()),
                     offsets=fe)
print(json.dumps(R['fe_model'], indent=1))

# 3) timing: ground counts, FE model with day-of-season
gt = mm[(mm.meth == 'ground') & mm.doy.between(30, 140)].copy()
c2 = gt.groupby('ss').size(); gt = gt[gt.ss.isin(c2[c2 >= 3].index)]
ft = smf.ols('y ~ C(ss) + C(ss):t + doy', data=gt).fit(cov_type='cluster',
      cov_kwds={'groups': pd.factorize(gt.ss.str.split('_').str[0])[0]})
R['timing'] = dict(n=int(ft.nobs), n_ss=int(gt.ss.nunique()), per10days_pct=100*(np.exp(10*ft.params['doy'])-1),
                   ci_per10=[100*(np.exp(10*x)-1) for x in ft.conf_int().loc['doy']])
doyd = d[d.meth == 'ground'].groupby('dec').doy.agg(['count', 'median']).dropna()
R['ground_doy_by_decade'] = {int(k): dict(n=int(v['count']), median_doy=float(v['median'])) for k, v in doyd.iterrows()}
print(json.dumps(R['timing'], indent=1)); print(doyd)

# 4) trend consequences: per-site log-linear slopes, raw vs ground-only vs offset-adjusted
off = {k: v['coef'] for k, v in fe.items()}; off['ground'] = 0.0
m['y_adj'] = m.y - m.meth.map(off)
def slopes(df, col):
    rows = []
    for ss, g in df.groupby('ss'):
        g = g.groupby('season_starting')[col].mean()
        if len(g) < 3 or g.index.max() - g.index.min() < 10: continue
        b = np.polyfit(g.index.values, g.values, 1)[0]
        rows.append(dict(ss=ss, sp=ss.split('_')[-1], slope=b))
    return pd.DataFrame(rows)
tr = {}
for lab, df, col in [('all_raw', m, 'y'), ('all_adjusted', m, 'y_adj'), ('ground_only', m[m.meth == 'ground'], 'y')]:
    s = slopes(df, col); s.to_csv(f'{out}/site_slopes_{lab}.csv', index=False)
    for sp, g in s.groupby('sp'):
        tr[f'{lab}_{sp}'] = dict(n_sites=len(g), median_pct_per_yr=100*(np.exp(g.slope.median())-1),
                                 frac_declining=float((g.slope < 0).mean()))
# same-site comparison: sites present in both raw and ground-only, flagged if any non-ground count
a = pd.read_csv(f'{out}/site_slopes_all_raw.csv'); b = pd.read_csv(f'{out}/site_slopes_ground_only.csv')
c = pd.read_csv(f'{out}/site_slopes_all_adjusted.csv')
j = a.merge(b, on=['ss','sp'], suffixes=('_raw','_gr')).merge(c.rename(columns={'slope':'slope_adj'}), on=['ss','sp'])
nong = m[m.meth != 'ground'].ss.unique(); j = j[j.ss.isin(nong)]
j['diff_raw'] = j.slope_raw - j.slope_gr; j['diff_adj'] = j.slope_adj - j.slope_gr
j.to_csv(f'{out}/slope_comparison_mixed_sites.csv', index=False)
R['trend'] = tr
R['mixed_sites'] = dict(n=len(j), median_diff_raw_pctyr=float(100*j.diff_raw.median()),
                        median_abs_diff_raw=float(100*j.diff_raw.abs().median()),
                        median_abs_diff_adj=float(100*j.diff_adj.abs().median()),
                        sign_flips_raw=int((np.sign(j.slope_raw) != np.sign(j.slope_gr)).sum()),
                        sign_flips_adj=int((np.sign(j.slope_adj) != np.sign(j.slope_gr)).sum()))
print(json.dumps(tr, indent=1)); print(json.dumps(R['mixed_sites'], indent=1))
json.dump(R, open(f'{out}/results.json', 'w'), indent=1, default=float)
