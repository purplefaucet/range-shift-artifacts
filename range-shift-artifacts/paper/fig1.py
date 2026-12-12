# Figure 1: Orthoptera northern-edge shifts, 1950-89 vs 2010-25 (numbers from range-shift-orthoptera/rerun-2026-12-11 logs)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, sys
K=111
rows=[('All records',1.763,1.271,2.229,(3.032,3.446)),
      ('Effort-matched by cell',-0.237,-0.748,0.257,(-0.789,-0.111)),
      ('Museum specimens only',-2.091,-2.775,-1.472,None)]
fig,ax=plt.subplots(figsize=(7,2.8))
for i,(lab,m,lo,hi,nul) in enumerate(rows):
    if nul: ax.fill_betweenx([i-0.3,i+0.3],nul[0]*K,nul[1]*K,color='#f2cc60',alpha=0.45,lw=0,label='Shuffled-label null (95%)' if i==0 else None)
    ax.errorbar(m*K,i,xerr=[[(m-lo)*K],[(hi-m)*K]],fmt='o',color='#1f6feb',capsize=3)
ax.axvline(0,color='k',lw=0.8); ax.set_yticks(range(3)); ax.set_yticklabels([r[0] for r in rows]); ax.invert_yaxis()
ax.set_xlabel('Mean northern-edge shift per species (km, + = north), 95% CI'); ax.legend(fontsize=8,loc='lower right')
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=200)
