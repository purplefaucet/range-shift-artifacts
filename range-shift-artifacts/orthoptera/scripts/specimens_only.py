# Within-source check: museum specimens in both periods (no iNaturalist). Same cleaning and edge metric.
import pandas as pd, numpy as np, sys
from scipy import stats
rng=np.random.default_rng(3)
df=pd.read_parquet(sys.argv[1]); p1s=int(sys.argv[2])
df=df[df.species.notna() & df.taxonrank.isin(['SPECIES','SUBSPECIES'])]
df=df[df.decimallatitude.notna()&df.decimallongitude.notna()&df.year.notna()]
df=df[~((df.decimallatitude==0)&(df.decimallongitude==0))]
df=df[(df.coordinateuncertaintyinmeters.isna())|(df.coordinateuncertaintyinmeters<=10000)]
df=df[(df.decimallongitude>-100)&(df.decimallongitude<-50)&(df.decimallatitude>=24)]
df=df.drop_duplicates(['species','decimallatitude','decimallongitude','year'])
df=df[df.basisofrecord.isin(['PRESERVED_SPECIMEN','MATERIAL_SAMPLE'])]
df['period']=np.where((df.year>=p1s)&(df.year<=1989),1,np.where((df.year>=2010)&(df.year<=2025),2,0)); df=df[df.period>0].copy()
df['clat']=np.floor(df.decimallatitude).astype(int); df['cell']=df.clat*1000+np.floor(df.decimallongitude).astype(int)
print('specimen records by period',df.groupby('period').size().to_dict(),'cells',df.groupby('period').cell.nunique().to_dict())
def shifts(sub,minc):
    oc=sub.groupby(['species','period']).cell.nunique().unstack()
    ok=oc[(oc[1]>=minc)&(oc[2]>=minc)].index; s=sub[sub.species.isin(ok)]
    e=s.groupby(['species','period']).clat.apply(lambda x: np.mean(np.sort(np.unique(x))[-3:])).unstack(); return e[2]-e[1]
for minc in (5,10):
    x=shifts(df,minc)
    if len(x)<5: print('minc',minc,'too few',len(x)); continue
    bs=[rng.choice(x.values,len(x)).mean() for _ in range(5000)]
    print(f'specimens only, raw, minc={minc}: n={len(x)} mean={x.mean():.3f} CI=({np.percentile(bs,2.5):.3f},{np.percentile(bs,97.5):.3f}) wilcoxon p={stats.wilcoxon(x.values).pvalue:.3g}')
