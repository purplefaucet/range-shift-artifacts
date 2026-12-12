# Penguin contrast case (MAPPPD)

Code and outputs for the penguin census section (version 3 of the paper).

## Data
MAPPPD version 5.0 (Oceanites, Inc. 2026; CC BY 4.0), file `AllCounts_V_5_0.csv`, downloaded 12 December 2026 from https://www.penguinmap.com (Download all). The data file is not included here; download it from MAPPPD.

## Run (Python 3 with pandas, numpy, statsmodels, matplotlib)
```
python3 analyze.py AllCounts_V_5_0.csv out        # method mix, same-season pairs, fixed-effects offsets, timing, colony trends
python3 extras.py AllCounts_V_5_0.csv out         # 2010s-to-2020s recounts, survey-date drift, site composition (run after analyze.py)
python3 overlap_check.py AllCounts_V_5_0.csv out  # drone vs ground pairs split by overlap with Hilton et al. 2026
python3 figure.py out                             # three-panel figure
```

## Outputs (`out/`)
- `results.json`, `extras.json`, `overlap_check.json`: summary numbers cited in the paper
- `method_mix_by_decade.csv`, `near_season_pairs.csv`, `uav_ground_same_season_pairs.csv`, `step_change_2010s_to_2020s.csv`
- `site_slopes_*.csv`, `slope_comparison_mixed_sites.csv`: per-colony trends
- `penguin_methods_figure.png`
