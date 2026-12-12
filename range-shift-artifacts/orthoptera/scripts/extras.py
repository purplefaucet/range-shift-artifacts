# Extra checks for the methods note (Dec 11). Same cleaning as analyze.py.
import pandas as pd, numpy as np, sys, json
rng=np.random.default_rng(7)
df=pd.read_parquet(sys.argv[1]); outdir=sys.argv[2]; p1start=int(sys.argv[3]) if len(sys.argv)>3 else 1950
df=df[df.species.notna() & df.taxonrank.isin(['SPECIES','SUBSPECIES'])]
df=df[df.occurrencestatus!='NOT_DETECTED']
_e=df[(df.year>=p1start)&(df.year<=1989)]
print('period-1 years, species-level records in US+CA (any longitude):',len(_e),'share with coordinates',round(_e.decimallatitude.notna().mean(),3))
_e=df[(df.year>=2010)&(df.year<=2025)]
print('period-2 same, share with coordinates',round(_e.decimallatitude.notna().mean(),3))
df=df[df.decimallatitude.notna()&df.decimallongitude.notna()&df.year.notna()]
df=df[~((df.decimallatitude==0)&(df.decimallongitude==0))]
df=df[(df.coordinateuncertaintyinmeters.isna())|(df.coordinateuncertaintyinmeters<=10000)]
df=df[~df.basisofrecord.isin(['FOSSIL_SPECIMEN','LIVING_SPECIMEN'])]
df=df[(df.decimallongitude>-100)&(df.decimallongitude<-50)&(df.decimallatitude>=24)]
df=df.drop_duplicates(['species','decimallatitude','decimallongitude','year'])
df['period']=np.where((df.year>=p1start)&(df.year<=1989),1,np.where((df.year>=2010)&(df.year<=2025),2,0))
df=df[df.period>0].copy()
df['clat']=np.floor(df.decimallatitude).astype(int); df['clon']=np.floor(df.decimallongitude).astype(int)
df['cell']=df.clat*1000+df.clon
inat='50c9509d-22c7-4a22-a47d-8c48425ef4a7'
df['src']=np.where(df.datasetkey==inat,'iNaturalist',np.where(df.basisofrecord.isin(['PRESERVED_SPECIMEN','MATERIAL_SAMPLE']),'Specimen','Other'))
print('records by period x source'); print(pd.crosstab(df.period,df.src,margins=True))
print('species per period', df.groupby('period').species.nunique().to_dict())
print('occupied cells per period', df.groupby('period').cell.nunique().to_dict())
print('record latitude quantiles by period'); print(df.groupby('period').decimallatitude.quantile([.1,.5,.9]).unstack().round(2))
print('record latitude quantiles by source (all periods)'); print(df.groupby('src').decimallatitude.quantile([.1,.5,.9]).unstack().round(2))
# share of records north of 42N and 45N
for t in (42,45): print(f'share north of {t}N by period', df.assign(n=df.decimallatitude>=t).groupby('period').n.mean().round(3).to_dict())
def shifts(sub, minc):
    oc=sub.groupby(['species','period']).cell.nunique().unstack()
    ok=oc[(oc[1]>=minc)&(oc[2]>=minc)].index
    s=sub[sub.species.isin(ok)]
    e=s.groupby(['species','period']).clat.apply(lambda x: np.mean(np.sort(np.unique(x))[-3:])).unstack()
    return (e[2]-e[1])
# Null on RAW data: shuffle species labels within period -> any mean shift is pure sampling artefact
raw=shifts(df,10); print('raw n',len(raw),'mean',round(raw.mean(),3))
rn=[]
for r in range(200):
    sh=df[['species','period','cell','clat']].copy()
    for p in (1,2):
        m=(sh.period==p).values; sh.loc[m,'species']=rng.permutation(sh.loc[m,'species'].values)
    rn.append(shifts(sh,10).mean())
rn=np.array(rn)
print(f'RAW NULL: mean={rn.mean():.3f} 2.5-97.5%=({np.percentile(rn,2.5):.3f},{np.percentile(rn,97.5):.3f})')
# raw restricted to the common cells (separates "new cells" from "more records in same cells")
eff=df.groupby(['cell','period']).size().unstack(fill_value=0); common=eff[(eff[1]>0)&(eff[2]>0)].index
rc=shifts(df[df.cell.isin(common)],10); print('raw, common cells only: n',len(rc),'mean',round(rc.mean(),3))
rc5=shifts(df,5); print('raw with minc=5: n',len(rc5),'mean',round(rc5.mean(),3))
# effort by latitude band, for the figure
df['band']=(np.floor(df.decimallatitude/2)*2).astype(int)
tab=df.groupby(['band','period','src']).size().rename('n').reset_index()
tab.to_csv(f'{outdir}/effort_by_lat_{p1start}.csv',index=False)
json.dump({'raw_null':rn.tolist(),'raw':raw.to_dict()},open(f'{outdir}/extras_{p1start}.json','w'))
