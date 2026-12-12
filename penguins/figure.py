"""Usage: python3 -I figure.py <outdir>"""
import sys, json, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
o = sys.argv[1]; R = json.load(open(f'{o}/results.json'))
BLUE, G1, G2, G3, INK = '#257de0', '#4d4d4d', '#9a9a9a', '#cfcfcf', '#222222'
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.edgecolor': '#999999', 'axes.labelcolor': INK, 'xtick.color': '#555555', 'ytick.color': '#555555'})
fig, ax = plt.subplots(1, 3, figsize=(14, 4.4), gridspec_kw=dict(width_ratios=[1.15, 1, 1]))
# A: method mix by decade
c = pd.read_csv(f'{o}/method_mix_by_decade.csv', index_col=0).loc[1970:2020]
labs = [f"{d}s" for d in c.index]; bottom = np.zeros(len(c))
for col, colr, nm in [('ground', G3, 'Ground'), ('aerial', G2, 'Aircraft'), ('vhr', G1, 'Satellite'),
                      ('uav', BLUE, 'Drone (UAV)')]:
    v = c[col].values * 100
    ax[0].bar(labs, v, bottom=bottom, color=colr, edgecolor='white', linewidth=1.5, label=nm, width=0.7)
    bottom += v
ax[0].bar(labs, 100 - bottom, bottom=bottom, color='white', edgecolor='#cccccc', linewidth=0.8, hatch='///', label='Ship or unknown', width=0.7)
ax[0].text(5, c.loc[2020,['ground','aerial','vhr']].sum()*100 + c.loc[2020,'uav']*50, '39%', ha='center', color='white', fontsize=10, fontweight='bold')
ax[0].set_ylabel('Share of nest counts (%)'); ax[0].set_ylim(0, 100)
ax[0].set_title('A. Drones went from 3% to 39% of counts', loc='left', fontsize=11, color=INK)
ax[0].legend(frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(0, -0.1), ncol=3)
# B: same-season drone vs ground pairs
P = pd.read_csv(f'{o}/near_season_pairs.csv')
u = P[(P.meth == 'uav') & (P.gap == 0)].lr; gg = P[(P.meth == 'ground') & (P.gap <= 1)].lr
pct = lambda x: 100 * (np.exp(x) - 1)
bins = np.linspace(-60, 100, 33)
ax[1].hist(np.clip(pct(gg), -60, 100), bins=bins, density=True, color=G3, label=f'Ground vs ground, 0-1 season apart (n={len(gg)})')
ax[1].hist(np.clip(pct(u), -60, 100), bins=bins, density=True, histtype='step', linewidth=2, color=BLUE, label=f'Drone vs ground, same season (n={len(u)})')
r = R['pairs_vs_ground']['uav_same']
ax[1].axvline(0, color='#777777', lw=1, ls=':')
ax[1].axvline(r['pct'], color=BLUE, lw=1.5)
ax[1].text(r['pct'] + 22, ax[1].get_ylim()[1] * 0.72, f"mean +{r['pct']:.0f}%\n(95% CI +{pct(r['ci'][0]):.0f} to +{pct(r['ci'][1]):.0f}%)", color=INK, fontsize=9)
ax[1].set_xlabel('Difference in nest count (%)'); ax[1].set_yticks([])
ax[1].set_title('B. Drone counts run ~10% higher than ground', loc='left', fontsize=11, color=INK)
ax[1].legend(frameon=False, fontsize=8, loc='upper left', bbox_to_anchor=(0, -0.13))
# C: per-colony trends, all methods vs ground only
j = pd.read_csv(f'{o}/slope_comparison_mixed_sites.csv')
x, y = pct(j.slope_gr), pct(j.slope_raw)
lim = [min(x.min(), y.min()) - 1, max(x.max(), y.max()) + 1]
ax[2].plot(lim, lim, color='#999999', lw=1, ls='--'); ax[2].text(lim[0] + 9, lim[0] + 5, 'no change', ha='left', color='#777777', fontsize=8)
ax[2].scatter(x, y, s=28, color=BLUE, edgecolor='white', linewidth=0.8, zorder=3)
ax[2].axhline(0, color='#dddddd', lw=0.8); ax[2].axvline(0, color='#dddddd', lw=0.8)
ax[2].set_xlim(lim); ax[2].set_ylim(lim)
ax[2].set_xlabel('Colony trend, ground counts only (%/yr)'); ax[2].set_ylabel('Colony trend, all methods (%/yr)')
ms = R['mixed_sites']
ax[2].set_title(f'C. Long-term colony trends barely move (n={ms["n"]})', loc='left', fontsize=11, color=INK)
fig.text(0.01, -0.06, 'Source: MAPPPD v5.0 (Oceanites 2026), Pygoscelis nest counts. Panel B clips values beyond -60% and +100% into the end bins.',
         fontsize=8, color='#666666')
fig.tight_layout(); fig.savefig(f'{o}/penguin_methods_figure.png', dpi=160, bbox_inches='tight')
