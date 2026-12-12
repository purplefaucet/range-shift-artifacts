# Range-edge shifts of eastern North American reptiles and amphibians, raw vs effort-matched.
# usage: analyze.py herps_raw.parquet outdir P1start P1end P2start P2end [reps]
import pandas as pd, numpy as np, sys, json
from scipy import stats
src,outdir=sys.argv[1],sys.argv[2]; a,b,c,d=map(int,sys.argv[3:7]); R=int(sys.argv[7]) if len(sys.argv)>7 else 100
rng=np.random.default_rng(42)
INAT='50c9509d-22c7-4a22-a47d-8c48425ef4a7'
# Species introduced to eastern North America (exclude: their spread is invasion, not climate tracking)
EXCL_GENERA={'Hemidactylus','Osteopilus','Iguana','Ctenosaura','Leiocephalus','Agama','Python','Indotyphlops','Ramphotyphlops',
 'Podarcis','Gekko','Tarentola','Basiliscus','Chamaeleo','Furcifer','Varanus','Boa','Xenopus','Gonatodes','Lygodactylus','Phelsuma','Tupinambis','Salvator','Caiman','Pelodiscus','Lepidodactylus','Cyclura','Gymnophthalmus','Trachylepis'}
EXCL_SPECIES={'Anolis sagrei','Anolis equestris','Anolis cristatellus','Anolis distichus','Anolis chlorocyanus','Anolis cybotes','Anolis garmani',
 'Eleutherodactylus planirostris','Eleutherodactylus coqui','Eleutherodactylus cystignathoides','Sphaerodactylus elegans','Sphaerodactylus argus',
 'Rhinella marina','Aspidoscelis motaguae','Ameiva ameiva','Norops sagrei'}
df=pd.read_parquet(src); n0=len(df)
df=df[df.species.notna() & df.taxonrank.isin(['SPECIES','SUBSPECIES'])]
df=df[df.occurrencestatus!='NOT_DETECTED']
df=df[df.decimallatitude.notna()&df.decimallongitude.notna()&df.year.notna()]
df=df[(df.coordinateuncertaintyinmeters.isna())|(df.coordinateuncertaintyinmeters<=10000)]
df=df[~df.basisofrecord.isin(['FOSSIL_SPECIMEN','LIVING_SPECIMEN'])]
df=df[~df.establishmentmeans.isin(['INTRODUCED','INVASIVE','MANAGED','NATURALISED'])]
df=df[(df.decimallongitude>-100)&(df.decimallongitude<-50)&(df.decimallatitude>=24)&(df.decimallatitude<70)]
df=df[~df.genus.isin(EXCL_GENERA)&~df.species.isin(EXCL_SPECIES)]
df=df.drop_duplicates(['species','decimallatitude','decimallongitude','year'])
df['period']=np.where(df.year.between(a,b),1,np.where(df.year.between(c,d),2,0))
df=df[df.period>0].copy()
df['grp']=np.where(df['class']=='Amphibia','Amphibians','Reptiles')
df['clat']=np.floor(df.decimallatitude).astype(int); df['clon']=np.floor(df.decimallongitude).astype(int)
df['cell']=df.clat*1000+df.clon
df['museum']=df.basisofrecord.isin(['PRESERVED_SPECIMEN','MATERIAL_SAMPLE'])
log={}
log['rows_snapshot_east']=n0; log['rows_clean']=len(df); log['by_period']=df.groupby('period').size().to_dict()
log['inat_share']=df.assign(i=df.datasetkey==INAT).groupby('period').i.mean().round(3).to_dict()
log['museum_share']=df.groupby('period').museum.mean().round(3).to_dict()
print(log,flush=True)

MINREC=1
def edges(sub,minc):
    u=sub[['species','period','clat','cell']]
    if MINREC>1:
        cnt=u.groupby(['species','period','cell']).size(); u=u.set_index(['species','period','cell']).loc[cnt[cnt>=MINREC].index].reset_index()
    u=u.drop_duplicates(['species','period','cell'])
    nc=u.groupby(['species','period']).cell.size().unstack()
    ok=nc[(nc.get(1,0)>=minc)&(nc.get(2,0)>=minc)].index
    u=u[u.species.isin(ok)].drop_duplicates(['species','period','clat']).sort_values('clat')
    g=u.groupby(['species','period']).clat
    N=g.apply(lambda x: x.values[-3:].mean()).unstack(); S=g.apply(lambda x: x.values[:3].mean()).unstack()
    return (N[2]-N[1]), (S[2]-S[1])

def match(sub, rarefy=True, shuffle=False):
    # equal herp records per cell per period (target-group effort), then equal records per species per period
    k=sub.groupby(['cell','period']).size().unstack(fill_value=0).min(axis=1)
    s=sub[sub.cell.map(k).fillna(0)>0].copy()
    s['r']=rng.random(len(s)); s['rk']=s.groupby(['cell','period']).r.rank(method='first')
    s=s[s.rk<=s.cell.map(k)]
    if shuffle:
        for p in (1,2):
            m=(s.period==p).values; s.loc[m,'species']=rng.permutation(s.loc[m,'species'].values)
    if rarefy:
        n=s.groupby(['species','period']).size().unstack(fill_value=0).min(axis=1)
        s['r']=rng.random(len(s)); s['rk']=s.groupby(['species','period']).r.rank(method='first')
        s=s[s.rk<=s.species.map(n)]
    return s

def bounded(sub):
    # species whose edge touches the southern/northern limit of the sampled grid in its longitude column
    eff=sub.groupby(['cell','period']).size().unstack(fill_value=0)
    cc=eff[(eff.get(1,0)>0)&(eff.get(2,0)>0)].index
    cells=sub[sub.cell.isin(cc)][['cell','clat','clon']].drop_duplicates()
    lo=cells.groupby('clon').clat.min(); hi=cells.groupby('clon').clat.max()
    u=sub[sub.cell.isin(cc)][['species','clat','clon']].drop_duplicates()
    sb=set(u[u.clat==u.clon.map(lo)].species); nb=set(u[u.clat==u.clon.map(hi)].species)
    return sb,nb

def summ(x):
    x=x.dropna()
    if len(x)<3: return {'n':len(x)}
    bs=[rng.choice(x.values,len(x)).mean() for _ in range(2000)]
    return {'n':int(len(x)),'mean':round(x.mean(),3),'median':round(x.median(),3),'ci':[round(np.percentile(bs,2.5),3),round(np.percentile(bs,97.5),3)],
            'n_pos':int((x>0).sum()),'n_neg':int((x<0).sum()),'wilcoxon_p':float(f"{stats.wilcoxon(x.values).pvalue:.3g}") if (x!=0).sum()>5 else None}

def run(sub,label,reps=R):
    sb,nb=bounded(sub)
    rawN,rawS=edges(sub,10)
    RN,RS,nullN,nullS,nullM=[],[],[],[],[]
    for r in range(reps):
        n,s=edges(match(sub),5); RN.append(n); RS.append(s)
        n,s=edges(match(sub,shuffle=True),5)
        nullN.append(n[~n.index.isin(nb)].mean()); nullS.append(s[~s.index.isin(sb)].mean())
        ok=~n.index.isin(nb|sb); nullM.append(((n+s)/2)[ok].mean())
    MN=pd.concat(RN,axis=1); MS=pd.concat(RS,axis=1)
    mN=MN[MN.notna().mean(axis=1)>=0.8].median(axis=1); mS=MS[MS.notna().mean(axis=1)>=0.8].median(axis=1)
    rawM=((rawN+rawS)/2)[~rawN.index.isin(nb|sb)]; fullM=((mN+mS)/2).dropna(); fullM=fullM[~fullM.index.isin(nb|sb)]
    rawW=(rawN-rawS)[~rawN.index.isin(nb|sb)]; fullW=(mN-mS).dropna(); fullW=fullW[~fullW.index.isin(nb|sb)]
    rawN=rawN[~rawN.index.isin(nb)]; rawS=rawS[~rawS.index.isin(sb)]
    mN=mN[~mN.index.isin(nb)]; mS=mS[~mS.index.isin(sb)]
    res={'label':label,'raw_north':summ(rawN),'raw_south':summ(rawS),'matched_north':summ(mN),'matched_south':summ(mS),
         'null_north':[round(np.nanmean(nullN),3),round(np.nanpercentile(nullN,2.5),3),round(np.nanpercentile(nullN,97.5),3)],
         'null_south':[round(np.nanmean(nullS),3),round(np.nanpercentile(nullS,2.5),3),round(np.nanpercentile(nullS,97.5),3)],
         'raw_midpoint':summ(rawM),'matched_midpoint':summ(fullM),'raw_width':summ(rawW),'matched_width':summ(fullW),
         'null_midpoint':[round(np.nanmean(nullM),3),round(np.nanpercentile(nullM,2.5),3),round(np.nanpercentile(nullM,97.5),3)],
         'n_south_bounded':len(sb),'n_north_bounded':len(nb)}
    both=pd.concat([mN.rename('n'),mS.rename('s')],axis=1).dropna()
    if len(both)>5: res['north_south_spearman']=round(stats.spearmanr(both.n,both.s)[0],3)
    print(json.dumps(res),flush=True)
    sp=pd.DataFrame({'raw_north':rawN,'matched_north':mN,'raw_south':rawS,'matched_south':mS,'matched_midpoint':fullM,'matched_width':fullW})
    return res,sp,np.array(nullN),np.array(nullS)

tag=f"{a}-{b}_vs_{c}-{d}"
out={'log':log}
res,sp,nN,nS=run(df,'all records'); out['all']=res
grp=df.drop_duplicates('species').set_index('species')[['grp','family','genus']]
sp=sp.join(grp); sp.to_csv(f"{outdir}/species_shifts_{tag}.csv")
json.dump({'null_north':nN.tolist(),'null_south':nS.tolist()},open(f"{outdir}/null_{tag}.json",'w'))
print('most contracted (matched width):',sp.matched_width.nsmallest(12).round(2).to_dict(),flush=True)
r2=max(20,R//3)
if '--main-only' not in sys.argv:
    for g in ('Amphibians','Reptiles'):
        out[g]=run(df[df.grp==g],g,reps=r2)[0]
    out['museum_only']=run(df[df.museum],'museum specimens only',reps=r2)[0]
    out['genus_level']=run(df.assign(species=df.genus),'genus level (immune to species splits)',reps=r2)[0]
    MINREC=2; out['min2rec']=run(df,'cells need 2+ records of the species',reps=r2)[0]; MINREC=1
json.dump(out,open(f"{outdir}/results_{tag}.json",'w'),indent=1)
print('DONE',flush=True)
