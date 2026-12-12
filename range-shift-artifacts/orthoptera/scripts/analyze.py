import pandas as pd, numpy as np, sys, json
from scipy import stats
rng=np.random.default_rng(42)
df=pd.read_parquet(sys.argv[1]); outdir=sys.argv[2]
n0=len(df)
df=df[df.species.notna() & df.taxonrank.isin(['SPECIES','SUBSPECIES'])]
df=df[df.occurrencestatus!='NOT_DETECTED']
df=df[df.decimallatitude.notna()&df.decimallongitude.notna()&df.year.notna()]
df=df[~((df.decimallatitude==0)&(df.decimallongitude==0))]
df=df[(df.coordinateuncertaintyinmeters.isna())|(df.coordinateuncertaintyinmeters<=10000)]
df=df[~df.basisofrecord.isin(['FOSSIL_SPECIMEN','LIVING_SPECIMEN'])]
df=df[(df.decimallongitude>-100)&(df.decimallongitude<-50)&(df.decimallatitude>=24)]
df=df.drop_duplicates(['species','decimallatitude','decimallongitude','year'])
df['period']=np.where((df.year>=1950)&(df.year<=1989),1,np.where((df.year>=2010)&(df.year<=2025),2,0))
df=df[df.period>0].copy()
df['clat']=np.floor(df.decimallatitude).astype(int); df['clon']=np.floor(df.decimallongitude).astype(int)
df['cell']=df.clat*1000+df.clon
print('rows raw',n0,'clean east NA in periods',len(df), df.groupby('period').size().to_dict())
inat='50c9509d-22c7-4a22-a47d-8c48425ef4a7'
print('iNat share by period', df.assign(i=df.datasetkey==inat).groupby('period').i.mean().round(3).to_dict())
print('specimen share by period', df.assign(s=df.basisofrecord.isin(['PRESERVED_SPECIMEN','MATERIAL_SAMPLE'])).groupby('period').s.mean().round(3).to_dict())
eff=df.groupby(['cell','period']).size().unstack(fill_value=0)
common=eff[(eff[1]>0)&(eff[2]>0)]
k=common.min(axis=1)
d=df[df.cell.isin(common.index)].reset_index(drop=True)
print('common cells',len(common),'records in them',len(d),'matched records per period',int(k.sum()))
def edge(lat_by_species):  # mean of 3 northernmost occupied cell latitudes (cell centre)
    return lat_by_species.apply(lambda s: np.mean(np.sort(np.unique(s))[-3:])+0.5)
def occupied(sub):  # number of occupied cells per species
    return sub.groupby('species').cell.nunique()
# raw shift (all records, no matching)
def shifts(sub, minc=5):
    oc=sub.groupby(['species','period']).cell.nunique().unstack()
    ok=oc[(oc[1]>=minc)&(oc[2]>=minc)].index
    s=sub[sub.species.isin(ok)]
    e=s.groupby(['species','period']).clat.apply(lambda x: np.mean(np.sort(np.unique(x))[-3:])).unstack()
    return (e[2]-e[1])
raw=shifts(df,10)
# effort matched subsampling
groups={c:{p:g.index.values for p,g in gg.groupby('period')} for c,gg in d.groupby('cell')}
kk=k.to_dict()
R=100; reps=[]; nulls=[]
for r in range(R):
    idx=np.concatenate([rng.choice(groups[c][p],kk[c],replace=False) for c in groups for p in (1,2)])
    sub=d.loc[idx]
    reps.append(shifts(sub,5))
    # null: shuffle species labels within period (keeps species record counts, removes species-specific geography)
    sh=sub.copy()
    for p in (1,2):
        m=sh.period==p; sh.loc[m,'species']=rng.permutation(sh.loc[m,'species'].values)
    nulls.append(shifts(sh,5).mean())
M=pd.concat(reps,axis=1)
keep=M.notna().mean(axis=1)>=0.8
med=M[keep].median(axis=1)
print('species raw',len(raw),'species matched',len(med))
def summ(x,name):
    bs=[rng.choice(x.values,len(x)).mean() for _ in range(5000)]
    w=stats.wilcoxon(x.values)
    print(f"{name}: n={len(x)} mean={x.mean():.3f} deg lat, median={x.median():.3f}, 95%CI=({np.percentile(bs,2.5):.3f},{np.percentile(bs,97.5):.3f}), north={int((x>0).sum())} south={int((x<0).sum())} zero={int((x==0).sum())}, wilcoxon p={w.pvalue:.3g}")
summ(raw,'RAW (no effort matching)')
summ(med,'EFFORT-MATCHED')
nul=np.array(nulls); obs=med.mean()
print(f"NULL (labels shuffled): mean={nul.mean():.3f}, 2.5-97.5%=({np.percentile(nul,2.5):.3f},{np.percentile(nul,97.5):.3f}); observed minus null mean={obs-nul.mean():.3f}")
fam=d.drop_duplicates('species').set_index('species').family
out=pd.DataFrame({'matched_shift_deg':med,'raw_shift_deg':raw.reindex(med.index),'family':fam.reindex(med.index)})
print(out.groupby('family').matched_shift_deg.agg(['count','mean','median']).round(3))
out.sort_values('matched_shift_deg').to_csv(f"{outdir}/species_shifts.csv")
print('top north', out.matched_shift_deg.nlargest(5).round(2).to_dict())
print('top south', out.matched_shift_deg.nsmallest(5).round(2).to_dict())
json.dump({'nulls':nul.tolist(),'obs_mean':obs},open(f"{outdir}/null.json",'w'))
