# Orthoptera northern-edge shift (1950-89 vs 2010-25) under alternative edge metrics.
# usage: sens_orth.py orthoptera.parquet outdir [reps]
import pandas as pd, numpy as np, sys, json
from scipy import stats
rng=np.random.default_rng(42)
df=pd.read_parquet(sys.argv[1]); outdir=sys.argv[2]; R=int(sys.argv[3]) if len(sys.argv)>3 else 100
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
eff=df.groupby(['cell','period']).size().unstack(fill_value=0)
common=eff[(eff[1]>0)&(eff[2]>0)]; k=common.min(axis=1)
d=df[df.cell.isin(common.index)].reset_index(drop=True)
groups={c:{p:g.index.values for p,g in gg.groupby('period')} for c,gg in d.groupby('cell')}; kk=k.to_dict()
def shifts(sub,mode,minc=5):
    oc=sub.groupby(['species','period']).cell.nunique().unstack()
    ok=oc[(oc[1]>=minc)&(oc[2]>=minc)].index
    s=sub[sub.species.isin(ok)]
    if mode=='p': e=s.groupby(['species','period']).decimallatitude.quantile(0.95).unstack()
    else: e=s.groupby(['species','period']).clat.apply(lambda x: np.mean(np.sort(np.unique(x))[-mode:])).unstack()
    return e[2]-e[1]
def summ(x):
    bs=[rng.choice(x.values,len(x)).mean() for _ in range(2000)]
    return {'n':len(x),'mean':round(x.mean(),3),'ci':[round(np.percentile(bs,2.5),3),round(np.percentile(bs,97.5),3)],'wilcoxon_p':float(f"{stats.wilcoxon(x.values).pvalue:.3g}")}
subs=[]
for r in range(R):
    idx=np.concatenate([rng.choice(groups[c][p],kk[c],replace=False) for c in groups for p in (1,2)])
    sub=d.loc[idx]; sh=sub.copy()
    for p in (1,2):
        m=sh.period==p; sh.loc[m,'species']=rng.permutation(sh.loc[m,'species'].values)
    subs.append((sub,sh))
out={}
for mode in [3,1,5,10,'p']:
    raw=shifts(df,mode,10); reps=[]; nul=[]
    for sub,sh in subs:
        reps.append(shifts(sub,mode)); nul.append(shifts(sh,mode).mean())
    M=pd.concat(reps,axis=1); med=M[M.notna().mean(axis=1)>=0.8].median(axis=1)
    nul=np.array(nul)
    out[str(mode)]={'raw':summ(raw),'matched':summ(med),'null':[round(nul.mean(),3),round(np.percentile(nul,2.5),3),round(np.percentile(nul,97.5),3)]}
    print(mode,json.dumps(out[str(mode)]),flush=True)
json.dump(out,open(f"{outdir}/sens_orth.json",'w'),indent=1)
print('DONE',flush=True)
