# Why is the effort-matched null shifted south? Check per-species record counts after matching.
import pandas as pd, numpy as np, sys
rng=np.random.default_rng(1)
df=pd.read_parquet(sys.argv[1]); p1s=int(sys.argv[2])
df=df[df.species.notna() & df.taxonrank.isin(['SPECIES','SUBSPECIES'])]
df=df[df.decimallatitude.notna()&df.decimallongitude.notna()&df.year.notna()]
df=df[~((df.decimallatitude==0)&(df.decimallongitude==0))]
df=df[(df.coordinateuncertaintyinmeters.isna())|(df.coordinateuncertaintyinmeters<=10000)]
df=df[~df.basisofrecord.isin(['FOSSIL_SPECIMEN','LIVING_SPECIMEN'])]
df=df[(df.decimallongitude>-100)&(df.decimallongitude<-50)&(df.decimallatitude>=24)]
df=df.drop_duplicates(['species','decimallatitude','decimallongitude','year'])
df['period']=np.where((df.year>=p1s)&(df.year<=1989),1,np.where((df.year>=2010)&(df.year<=2025),2,0)); df=df[df.period>0]
df['cell']=np.floor(df.decimallatitude).astype(int)*1000+np.floor(df.decimallongitude).astype(int)
eff=df.groupby(['cell','period']).size().unstack(fill_value=0); common=eff[(eff[1]>0)&(eff[2]>0)]; k=common.min(axis=1).to_dict()
d=df[df.cell.isin(common.index)].reset_index(drop=True)
idx=np.concatenate([rng.choice(g.index.values,k[c],replace=False) for (c,p),g in d.groupby(['cell','period'])])
s=d.loc[idx]
n=s.groupby(['species','period']).size().unstack(fill_value=0)
oc=s.groupby(['species','period']).cell.nunique().unstack(fill_value=0)
ok=oc[(oc[1]>=5)&(oc[2]>=5)].index
r=np.log2((n.loc[ok,2])/(n.loc[ok,1]))
print('species',len(ok),'median log2(n2/n1)',round(r.median(),2),'share with fewer records in recent',round((r<0).mean(),2))
print('median occupied cells p1,p2', oc.loc[ok,1].median(), oc.loc[ok,2].median())
def simpson(x): p=x/x.sum(); return 1/(p**2).sum()
print('effective number of species (inverse Simpson) p1,p2', round(simpson(n[1][n[1]>0]),1), round(simpson(n[2][n[2]>0]),1))
print('top-10 species share of records p1,p2', round(n[1].nlargest(10).sum()/n[1].sum(),3), round(n[2].nlargest(10).sum()/n[2].sum(),3))
