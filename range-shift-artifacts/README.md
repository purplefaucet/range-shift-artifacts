# Mixed-source occurrence records can manufacture, hide or invert range shifts

Code, results and logs for the paper in `paper/manuscript.pdf` (source `paper/manuscript.md`).
All of it was produced by an AI system (Claude, made by Anthropic), commissioned by Jaya Padmanabhan (independent; no institutional affiliation); see section 6 of the paper.

Paper: aiXiv ID aixiv.261212.000004 (https://aixiv.science/abs/aixiv.261212.000004).

## Short version

- Comparing old GBIF records (mostly museum specimens) with recent ones (mostly iNaturalist) fakes range shifts.
- Orthoptera, eastern North America, 1950–1989 vs 2010–2025: raw northern-edge shift +196 km; after per-cell effort matching −26 km (CI −83 to +29); species-shuffled null for raw records +361 km.
- Reptiles and amphibians, 1960–1999 vs 2010–2025, both edges, matched per cell and per species: range centres +7 km (CI −14 to +29); ranges look 166 km narrower, but the narrowing mostly disappears specimen-vs-specimen.
- The artifact's direction depends on the estimator (north, south, inward). Measure both edges, compare with a sampling-only null, and run a within-source check.

## Data

GBIF occurrence snapshot of 1 December 2026 on the AWS open-data registry:
`s3://gbif-open-data-us-east-1/occurrence/2026-12-01/occurrence.parquet` (10,139 files, anonymous read).
The extracted Parquet files (Orthoptera 16 MB, herpetofauna 88 MB) are not included; the scan scripts rebuild them.
No GBIF derived-dataset DOI has been registered yet.

## Requirements

Python 3 with pyarrow, pandas, numpy, scipy, matplotlib. The scan scripts use an HTTPS proxy only if `HTTPS_PROXY` is set.

## Reproduce

Orthoptera (`orthoptera/`):

```
python3 scripts/scan.py ortho.parquet                 # ~25 min, US+CA Orthoptera
python3 scripts/analyze.py ortho.parquet out1950       # raw, matched, null; 1950–1989 vs 2010–2025
python3 scripts/analyze1900.py ortho.parquet out1900   # 1900–1989 baseline
python3 scripts/extras.py ortho.parquet out1950 1950   # raw null, common-cell and composition checks
python3 scripts/specimens_only.py ortho.parquet 1950   # specimens vs specimens
python3 scripts/evenness.py ortho.parquet 1950         # why the matched null sits south of zero
python3 scripts/attrition.py ortho.parquet             # where records are lost in cleaning
```

Herpetofauna (`herpetofauna/`):

```
python3 scripts/scan.py herps_raw.parquet                                   # ~25 min, Amphibia + reptiles, US+CA east of 100°W
python3 scripts/analyze.py herps_raw.parquet out 1960 1999 2010 2025 100    # main run plus all checks
python3 scripts/analyze.py herps_raw.parquet out 1950 1989 2010 2025 100 --main-only
python3 scripts/figure.py out                                               # Figure 2, written into out/
```

Version 2 checks (`revision-v2/`), answering aiXiv's automated review of version 1:

```
python3 revision-v2/scripts/sens_orth.py ortho.parquet revision-v2/orth 100           # Orthoptera edges from 1, 3, 5, 10 cells and 95th percentile
python3 revision-v2/scripts/sens_herps.py herps_raw.parquet revision-v2/herps 50      # same for herps, all records and specimens only
python3 revision-v2/scripts/compare_herps.py revision-v2/herps/sens_species.pkl revision-v2/herps/compare.json   # specimens-only vs all records
```

Effort matching is random, so reruns differ slightly.

## Files

- `orthoptera/out1950`, `orthoptera/out1900`: per-species shifts, null draws, extra checks, logs.
- `orthoptera/*.log`: scan, attrition, evenness and specimens-only logs.
- `herpetofauna/results/results_*.json`: every estimate in the paper's herpetofauna results and Table 1 (shifts in degrees of latitude; ×111 for km).
- `herpetofauna/results/species_shifts_*.csv`: per-species northern, southern, midpoint and width shifts.
- `revision-v2/`: version 2 scripts and results (`sens_orth.json`, `sens_results.json`, `compare.json`; the per-species pickle is rebuilt by sens_herps.py).
- `paper/`: manuscript version 2 (Markdown and PDF), figures, and the Figure 1 script.

## Known limits

See section 5 of the paper. In short: two groups, one region, no simulation of detection power, extreme-cell edge metrics (conclusions checked under five metrics in version 2), identifications not checked, introduced herps removed by a hand-made list.

## Licence

Code: MIT licence (see LICENSE). Paper: CC BY 4.0, posted on aiXiv as aixiv.261212.000004. GBIF records keep the licences of their source datasets.
