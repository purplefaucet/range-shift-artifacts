"""Extra checks. Usage: python3 -I extras.py <AllCounts csv> <outdir>"""
import sys, json, re, numpy as np, pandas as pd
import statsmodels.formula.api as smf
rng = np.random.default_rng(2)
d = pd.read_csv(sys.argv[1]); out = sys.argv[2]; E = {}
d = d[d.common_name.isin(['adelie penguin','gentoo penguin','chinstrap penguin']) & (d.count_type=='nests') & (d.penguin_count>0)].copy()
vm = {'ground':'ground','ground photo':'ground','uav':'uav','aerial':'aerial','aerial photo':'aerial','vhr':'vhr','offshore vessel':'vessel'}
d['meth'] = d.vantage.map(vm); d['sp'] = d.common_name.str.split().str[0]; d['ss'] = d.site_id+'_'+d.sp; d['y'] = np.log(d.penguin_count)
d['site'] = d.site_id
# who supplied the UAV counts
u = d[d.meth=='uav']
refs = u.reference.str.extract(r'id=""?([a-z]+\d{4})', flags=re.I)[0].fillna(u.reference.str.extract(r'id="([^"]+)"')[0])
E['uav_refs_top'] = refs.value_counts().head(8).to_dict(); E['uav_regions'] = u.cammlr_region.value_counts().to_dict()
E['uav_species'] = u.sp.value_counts().to_dict(); E['uav_seasons'] = [int(u.season_starting.min()), int(u.season_starting.max())]
# (a) step-change check: same site-species, last ground count 2010-2019 -> first count 2020+, by method of the later count
m = d.dropna(subset=['meth']).groupby(['ss','sp','site','season_starting','meth'],as_index=False).y.mean()
rows=[]
for ss,g in m.groupby('ss'):
    pre = g[(g.meth=='ground') & g.season_starting.between(2010,2019)]
    post = g[g.season_starting>=2020]
    if pre.empty or post.empty: continue
    a = pre.sort_values('season_starting').iloc[-1]
    for meth in ['ground','uav']:
        b = post[post.meth==meth]
        if b.empty: continue
        b = b.sort_values('season_starting').iloc[0]
        rows.append(dict(ss=ss, sp=a.sp, site=a.site, later=meth, years=b.season_starting-a.season_starting,
                         dlog_per_yr=(b.y-a.y)/(b.season_starting-a.season_starting)))
S = pd.DataFrame(rows); S.to_csv(f'{out}/step_change_2010s_to_2020s.csv', index=False)
f = smf.ols('dlog_per_yr ~ C(later) + C(sp)', S).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(S.site)[0]})
E['step'] = dict(n=len(S), n_by_later=S.later.value_counts().to_dict(),
                 mean_pctyr_by_later={k: 100*(np.exp(v)-1) for k,v in S.groupby('later').dlog_per_yr.mean().items()},
                 mean_years_by_later=S.groupby('later').years.mean().to_dict(),
                 uav_minus_ground_pctyr=100*f.params['C(later)[T.uav]'],
                 ci=[100*x for x in f.conf_int().loc['C(later)[T.uav]']])
# (b) within-site drift of ground survey date
ok = d.month.notna() & d.day.notna()
yr = np.where(d.month>=7, d.season_starting, d.season_starting+1)
dt = pd.to_datetime(dict(year=np.where(ok,yr,2000), month=d.month.fillna(1).astype(int), day=d.day.fillna(1).astype(int)), errors='coerce')
d['doy'] = np.where(ok, (dt - pd.to_datetime(d.season_starting.astype(str)+'-10-01')).dt.days, np.nan)
g = d[(d.meth=='ground') & d.doy.between(30,140)].copy(); g['t'] = (g.season_starting-2000)/10
c = g.groupby('ss').size(); g = g[g.ss.isin(c[c>=3].index)]
fd = smf.ols('doy ~ C(ss) + t', g).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(g.site)[0]})
E['doy_drift_days_per_decade'] = dict(est=float(fd.params['t']), ci=[float(x) for x in fd.conf_int().loc['t']], n=int(fd.nobs), n_ss=int(g.ss.nunique()))
# timing slope by species
ts = {}
for sp, h in g.groupby('sp'):
    ft = smf.ols('y ~ C(ss) + C(ss):t + doy', h).fit(cov_type='cluster', cov_kwds={'groups': pd.factorize(h.site)[0]})
    ts[sp] = dict(n=int(ft.nobs), per10=100*(np.exp(10*ft.params['doy'])-1), ci=[100*(np.exp(10*x)-1) for x in ft.conf_int().loc['doy']])
E['timing_by_species'] = ts
# (c) Adelie composition check: raw-all slopes restricted to ground-only site set
a = pd.read_csv(f'{out}/site_slopes_all_raw.csv'); b = pd.read_csv(f'{out}/site_slopes_ground_only.csv')
comp = {}
for sp in ['adelie','chinstrap','gentoo']:
    A = a[a.sp==sp]; B = b[b.sp==sp]
    inB = A[A.ss.isin(B.ss)]; notB = A[~A.ss.isin(B.ss)]
    reg = d.drop_duplicates('ss').set_index('ss').cammlr_region
    comp[sp] = dict(all_sites=len(A), shared=len(inB), median_shared_raw=100*(np.exp(inB.slope.median())-1),
                    median_ground=100*(np.exp(B.slope.median())-1),
                    n_extra=len(notB), median_extra=100*(np.exp(notB.slope.median())-1) if len(notB) else None,
                    extra_regions=reg.reindex(notB.ss).value_counts().to_dict())
E['composition'] = comp
json.dump(E, open(f'{out}/extras.json','w'), indent=1, default=float); print(json.dumps(E, indent=1, default=float))
