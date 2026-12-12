import pandas as pd, numpy as np, sys
df=pd.read_parquet(sys.argv[1])
def rep(d,lab):
    p1=d[(d.year>=1950)&(d.year<=1989)]; p2=d[(d.year>=2010)&(d.year<=2025)]
    print(f'{lab:45s} p1={len(p1):>8} p2={len(p2):>8}')
rep(df,'all US+CA Orthoptera')
df=df[df.species.notna() & df.taxonrank.isin(['SPECIES','SUBSPECIES'])]; rep(df,'species-level')
df=df[df.occurrencestatus!='NOT_DETECTED']; rep(df,'not NOT_DETECTED')
df=df[df.decimallatitude.notna()&df.decimallongitude.notna()&df.year.notna()]; rep(df,'has coordinates')
df=df[~((df.decimallatitude==0)&(df.decimallongitude==0))]; rep(df,'not 0,0')
print(' p1 uncertainty NA share', round(df[(df.year>=1950)&(df.year<=1989)].coordinateuncertaintyinmeters.isna().mean(),3))
df=df[(df.coordinateuncertaintyinmeters.isna())|(df.coordinateuncertaintyinmeters<=10000)]; rep(df,'uncertainty <=10 km or missing')
df=df[~df.basisofrecord.isin(['FOSSIL_SPECIMEN','LIVING_SPECIMEN'])]; rep(df,'no fossil/living')
df=df[(df.decimallongitude>-100)&(df.decimallongitude<-50)&(df.decimallatitude>=24)]; rep(df,'east of 100W, >=24N')
df=df.drop_duplicates(['species','decimallatitude','decimallongitude','year']); rep(df,'deduplicated species-site-year')
