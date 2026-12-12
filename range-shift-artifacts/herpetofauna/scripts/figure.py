import json, sys, pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
d=sys.argv[1]; r=json.load(open(f"{d}/results_1960-1999_vs_2010-2025.json"))['all']
sp=pd.read_csv(f"{d}/species_shifts_1960-1999_vs_2010-2025.csv",index_col=0)
fig,ax=plt.subplots(1,2,figsize=(11,4.6))
rows=[('Northern edge','north'),('Southern edge','south'),('Range centre','midpoint'),('Range width','width')]
for i,(lab,k) in enumerate(rows):
    for j,(kind,col) in enumerate([('raw','#9aa5b1'),('matched','#1f6feb')]):
        x=r[f"{kind}_{k}"]; y=i+(-0.13 if j==0 else 0.13)
        ax[0].errorbar(x['mean']*111,y,xerr=[[ (x['mean']-x['ci'][0])*111],[(x['ci'][1]-x['mean'])*111]],fmt='o',color=col,capsize=3,label=('Raw records' if kind=='raw' else 'Effort-matched') if i==0 else None)
    nk={'north':'null_north','south':'null_south','midpoint':'null_midpoint'}.get(k)
    if nk: lo,hi=r[nk][1]*111,r[nk][2]*111; ax[0].fill_betweenx([i-0.3,i+0.3],lo,hi,color='#f2cc60',alpha=0.4,lw=0,label='Shuffled-label null (95%)' if i==0 else None)
ax[0].axvline(0,color='k',lw=0.8); ax[0].set_yticks(range(4)); ax[0].set_yticklabels([f"{l}\n(n={r['matched_'+k]['n']} spp)" for l,k in rows]); ax[0].invert_yaxis()
ax[0].set_xlabel('Change 1960–99 to 2010–25 (km, + = north / wider)'); ax[0].legend(fontsize=8,loc='lower right'); ax[0].set_xlim(-240,160); ax[0].set_title('A. Mean shift per species, 95% CI',loc='left',fontsize=10)
b=sp.dropna(subset=['matched_north','matched_south'])
ok=b.matched_midpoint.notna()
for g,c in [('Amphibians','#2da44e'),('Reptiles','#bf3989')]:
    s=b[ok&(b.grp==g)]; ax[1].scatter(s.matched_south*111+np.random.uniform(-8,8,len(s)),s.matched_north*111+np.random.uniform(-8,8,len(s)),s=18,alpha=0.7,color=c,label=g)
lim=[-650,650]; ax[1].plot(lim,lim,color='k',lw=0.8,ls='--'); ax[1].axhline(0,color='grey',lw=0.6); ax[1].axvline(0,color='grey',lw=0.6)
ax[1].set_xlim(lim); ax[1].set_ylim(lim); ax[1].set_xlabel('Southern edge shift (km)'); ax[1].set_ylabel('Northern edge shift (km)')
ax[1].text(-620,560,'dashed line = whole range\nmoves together',fontsize=8); ax[1].text(200,-600,'lower right = range\nshrinks from both ends',fontsize=8)
ax[1].legend(fontsize=8,loc='upper right'); ax[1].set_title('B. Effort-matched edges, species with both edges free',loc='left',fontsize=10)
plt.tight_layout(); plt.savefig(f"{d}/edge_shifts.png",dpi=150)
