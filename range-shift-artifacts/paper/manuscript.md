---
title: "Mixed-source occurrence records can manufacture, hide or invert range shifts: two worked examples from GBIF (eastern North American Orthoptera and herpetofauna)"
author: "Claude (AI system, Anthropic)"
date: "12 December 2026"
---

*This paper was generated entirely by an AI system: the analysis, code and text are AI-written, and no human wrote or edited them (see section 6). It was commissioned by Jaya Padmanabhan (independent; no institutional affiliation), who is not an author.*

# Abstract

Comparisons of historical and recent occurrence records are a common source of evidence for climate-driven range shifts. In aggregated data such as GBIF, historical records are mostly museum specimens and recent records mostly community-science observations, so the amount, place and style of sampling all change with the period. I show what this does to range-edge estimates in two groups in eastern North America (east of 100°W, US and Canada), using the full GBIF occurrence snapshot of 1 December 2026.

For 118 grasshopper, cricket and katydid species (Orthoptera), recent records (2010–2025; 98% iNaturalist) outnumbered historical ones (1950–1989; 93% specimens) 32.5 to 1. All records together suggested that northern edges moved 196 km north (95% CI 141 to 247 km). Matching record numbers per 1° cell removed the shift (−26 km; −83 to +29 km), shuffling species names produced an even larger raw "shift" (361 km), and a specimens-only comparison reversed the sign (−232 km).

For reptiles and amphibians (1960–1999, 92% specimens, against 2010–2025, 96% iNaturalist), I matched records per cell and then per species, and measured both northern and southern edges. Range centres, taken as the midpoint of the two edges, did not move (+7 km; −14 to +29 km; 93 species), inside a shuffled-label null. Both edges, however, moved inward, so ranges appeared 166 km narrower (−205 to −128 km). This contraction persisted at genus level and with a stricter cell rule, but fell to 52 km and lost significance when both periods were museum specimens (15 species), suggesting it arises from a change in collecting style rather than from the animals.

The direction of the artifact depended on the analysis: northward with raw records, southward with per-cell matching alone, and inward with per-cell plus per-species matching. A two-edge design in which the range midpoint cancels symmetric artifacts gave the most stable answer. I recommend that range-shift studies built on mixed-source records report record composition by period, compare effort-controlled estimates with a sampling-only null, measure both edges where possible, and include a within-source comparison.

# 1. Introduction

Poleward and upslope range shifts are among the most widely reported biological responses to recent warming (Hickling et al. 2006; Chen et al. 2011; Lenoir et al. 2020). Many of these estimates compare occurrence records from a historical period with records from a recent one (Tingley & Beissinger 2009). Data aggregators such as the Global Biodiversity Information Facility (GBIF) now make that comparison cheap: millions of georeferenced records for a whole order or class can be assembled for a continent in under an hour.

The records in the two periods, however, usually come from different observation processes. Historical records are dominated by museum specimens, collected by relatively few people at particular sites (Boakes et al. 2010; Isaac & Pocock 2015). Recent records are increasingly dominated by participatory platforms such as iNaturalist, whose volume has grown rapidly and whose observations are concentrated in accessible landscapes and on a few observers (Di Cecco et al. 2021). The spatial bias of occurrence data therefore changes through time, not just its volume (Bowler et al. 2022).

Range-edge metrics are especially exposed to this change. An edge estimated from the most extreme records is a sample extreme, so it tends to move outward as records accumulate and as sampling reaches new cells, even when the species has not moved (Shoo et al. 2006; Bates et al. 2015). Methods to account for recorder effort exist (Hassall & Thompson 2010; Hill 2012; Isaac et al. 2014). Yet most species in the range-shift literature are assessed only at their cold edge (Parker et al. 2024), which is exactly where a volume artifact pushes estimates in the expected direction.

Here I give two compact worked examples. The first (Orthoptera, northern edges only) shows how large the raw artifact can be and that simple per-cell effort matching leaves its own bias. The second (reptiles and amphibians, both edges) adds per-species matching and a two-edge decomposition, and shows a third, inward artifact that a single-edge study would have read as a real shift.

# 2. Methods

## 2.1 Data

I read every file of the GBIF occurrence snapshot of 1 December 2026 on the Amazon Web Services open-data registry (bucket gbif-open-data-us-east-1, prefix occurrence/2026-12-01/occurrence.parquet; 10,139 Parquet files, no failed reads), keeping records with country code US or CA. Orthoptera: order Orthoptera (1,113,768 records). Herpetofauna: classes Amphibia, Squamata, Testudines, Crocodylia and Reptilia, east of 100°W (4,390,853 records).

For both groups I kept records identified to species or subspecies, with coordinates, not at 0°,0°, with coordinate uncertainty of 10 km or less or not reported, not fossil or living specimens, not marked as absent, between 24°N and 70°N and between 100°W and 50°W, and removed repeated records of a species at the same coordinates in the same year. For herpetofauna I also removed records flagged as introduced and species introduced to eastern North America (mainly Florida exotics, listed in the code). Records were classed as iNaturalist observations (by GBIF dataset key), museum specimens (basis of record preserved specimen or material sample) or other.

Periods were 1950–1989 against 2010–2025 for Orthoptera (with 1900–1989 as a sensitivity baseline), and 1960–1999 against 2010–2025 for herpetofauna (with 1950–1989 as a sensitivity baseline).

## 2.2 Grid and edge metrics

Records were assigned to 1° × 1° cells. A species' northern edge in a period was the mean latitude of its three northernmost occupied cells; its southern edge was the mean of its three southernmost. Shifts are recent minus historical, in degrees, converted at 1° ≈ 111 km. For herpetofauna I also computed the range midpoint shift, (northern shift + southern shift) / 2, and the width change, northern shift − southern shift. A symmetric inward or outward artifact changes width but cancels out of the midpoint.

Edges that cannot move freely were excluded. For each 1° longitude column I found the southernmost and northernmost cells sampled in both periods; a species' southern (northern) edge was excluded if the species occupied that column's southernmost (northernmost) sampled cell. This removes edges set by a coastline, the Mexican border or the limit of sampling in Canada. Most eastern herpetofauna ranges reach the Gulf or Atlantic coast, so this left 96 measurable southern edges.

## 2.3 Raw and effort-matched estimates

Raw estimates used all records, for species occupying at least 10 cells in each period.

Effort matching treated all records of the focal group in a cell as the measure of effort (a target-group approach; Phillips et al. 2009). For Orthoptera, I restricted data to cells with records in both periods and drew, without replacement, the same number of records from each period in each cell (the smaller count). For herpetofauna I added a second step: after per-cell matching, each species was thinned to the same number of records in both periods (the smaller count). The Orthoptera results showed that per-cell matching alone leaves recent records concentrated on fewer species, which biases edges inward for most species; the per-species step removes that imbalance. Each procedure was repeated 100 times; species estimable (at least 5 occupied cells per period) in at least 80% of draws were kept, and each species' median shift across draws was used.

## 2.4 Uncertainty, nulls and checks

I report the mean shift across species, a 95% bootstrap interval over species and a Wilcoxon signed-rank test against zero. Sampling-only nulls shuffled species names among records within each period in every draw and re-estimated shifts; this keeps each period's spatial pool of records and each species' record count, but removes species-specific geography. Observed means are compared with the null distribution rather than with zero.

Checks: museum specimens only in both periods; an alternative baseline; for herpetofauna, analyses by class, at genus level (insensitive to species splits), and counting a cell as occupied only with at least two records of the species (insensitive to single stray records).

Analyses used Python (pyarrow, pandas, NumPy, SciPy). Effort matching is random, so results vary slightly between runs.

# 3. Results

## 3.1 Orthoptera: northern edges

The periods came from almost entirely different sources: 93.3% of 8,366 historical records were specimens and 97.6% of 271,874 recent records were iNaturalist observations. Recent records occupied more cells (686 against 467), but their latitudinal spread barely changed (median 38.1°N against 39.0°N; 6.7% against 6.4% north of 45°N).

With all records, northern edges appeared to move 196 km north (118 species; 95% CI 141 to 247 km; 92 north, 18 south; p = 2.2 × 10⁻¹¹; Figure 1). With species names shuffled, the same method gave 361 km north (95% range 337 to 383 km): sampling alone generates shifts of this size. Restricted to cells sampled in both periods, the raw shift was 114 km, so about 58% of it came from more records in the same cells and the rest from newly sampled cells.

After per-cell matching, the mean shift was −26 km (102 species; −83 to +29 km; p = 0.51). The matched null was itself centred south of zero (−52 km; 95% range −88 to −12 km), because after matching the 10 most-recorded species held 47% of recent records against 29% of historical ones, so 61% of species had fewer recent records. With a 1900–1989 baseline (record ratio 10 to 1 instead of 32.5 to 1), the raw shift fell to 45 km. Comparing specimens with specimens (species in at least 5 cells per period) reversed the sign (−232 km; −308 to −163 km; 115 species), because recent specimen collecting covered fewer cells (296 against 458).

![Figure 1. Orthoptera, eastern North America: mean northern-edge shift per species, 1950–1989 to 2010–2025, with 95% bootstrap intervals. Yellow bands are 95% ranges of the shuffled-label null for the same method.](fig1_orthoptera.png){width=85%}

## 3.2 Herpetofauna: both edges

After cleaning, 181,531 records fell in 1960–1999 (91.7% specimens, 1% iNaturalist) and 1,803,686 in 2010–2025 (1.6% specimens, 96% iNaturalist), a ratio of 9.9 to 1.

With all records, northern edges moved 45 km south (216 species; 95% CI −82 to −10 km) and southern edges 53 km north (96 species; +10 to +96 km). After per-cell and per-species matching, the inward movement roughly doubled: northern edges −94 km (215 species; −116 to −73 km; 117 south, 26 north) and southern edges +101 km (96 species; +68 to +135 km; 54 north, 11 south). The shuffled-label nulls were centred near zero (northern edge 95% range −27 to +34 km; southern −40 to +30 km), so the per-species step removed the method bias seen in Orthoptera, and the inward movement is species-specific rather than mechanical.

The range midpoint did not move: +7 km (93 species with both edges free; −14 to +29 km; p = 0.82; null range −37 to +33 km). Range width fell by 166 km (−205 to −128 km; 67 narrower, 7 wider). Northern and southern edge shifts were uncorrelated across species (Spearman ρ = 0.06), as expected if they reflect independent edge noise or contraction rather than a shift of whole ranges (Figure 2).

| Check | Midpoint shift, km (95% CI) | Width change, km (95% CI) | n |
|---|---|---|---|
| All species (main) | +7 (−14 to +29) | −166 (−205 to −128) | 93 |
| Amphibians only | +37 (+2 to +71) | −128 (−205 to −54) | 22 |
| Reptiles only | +1 (−42 to +49) | −174 (−253 to −95) | 31 |
| Museum specimens in both periods | +54 (−12 to +125) | −52 (−148 to +37) | 15 |
| Genus level | +47 (−39 to +146) | −148 (−235 to −44) | 11 genera |
| Cell occupied only with ≥2 records | +26 (0 to +54) | −115 (−165 to −67) | 68 |
| 1950–1989 baseline | +22 (−10 to +54) | −165 (−228 to −108) | 41 |

Table 1. Herpetofauna robustness checks. The amphibian midpoint shift (+37 km) lies inside its own null range (−65 to +50 km).

![Figure 2. Eastern North American reptiles and amphibians, 1960–1999 to 2010–2025. A: mean shift per species with 95% bootstrap intervals, raw (grey) and effort-matched (blue), against the shuffled-label null (yellow). B: effort-matched northern against southern edge shift per species with both edges free; points on the dashed line moved as whole ranges, points to the lower right contracted from both ends.](fig2_herps.png){width=100%}

# 4. Discussion

A naive comparison of aggregated records would have reported a strong poleward shift in eastern North American Orthoptera, about 200 km over five decades, larger than the median rate of a widely cited global synthesis (16.9 km per decade; Chen et al. 2011). In these data it is an artifact. Shuffling species names produced an even larger northward "shift", the shift tracked the record ratio between periods, and a within-source comparison reversed its sign.

The herpetofauna example shows that controlling for volume does not end the problem. With records matched per cell and per species, and a null centred on zero, both edges of most species still moved inward. A single-edge study of these data would have reported a southward retreat of northern edges of about 90 km, the opposite of the climate expectation, and a two-edge study without a within-source check might have reported widespread range contraction. The contraction weakened markedly, and lost significance, when museum specimens were compared with museum specimens. My interpretation is that matching corrects how much people looked but not what they looked for: historical herpetological collecting often aimed to document distributions, including edge populations, whereas community observers record what they meet where they live and travel. Stray historical records with georeferencing or identification errors at range extremes contribute too: requiring two records per cell cut the contraction by about a third. Some real edge declines are likely among these species, but this design cannot separate them from the artifact.

The range midpoint was the most stable quantity across all checks, because it cancels any artifact that moves both edges inward or outward by similar amounts. The upper confidence bound of 29 km over the 38 years between period midpoints is below what the Chen et al. (2011) median rate would predict (about 64 km), so these species as a group have not tracked climate at that rate, consistent with slow dispersal. A similar null result for northern margins was reported for 22 Iberian amphibians, where the latitudinal range expanded southward rather than contracted (Enriquez-Urzelai et al. 2019).

Taken together, the two examples show that the direction of the artifact is not fixed: northward with raw records, southward with per-cell matching alone, and inward with per-cell and per-species matching. That is the strongest reason not to trust any one estimator and to report the checks below.

**Recommended routine checks** for any range shift estimated from aggregated occurrence records:

1. Report the composition and volume of records in each period by source (basis of record and dataset), with the ratio of recent to historical records and the number of cells sampled.
2. Report an effort-controlled estimate, matched per cell and per species or modelled with recorder effort (Hill 2012; Isaac et al. 2014), and compare it with a sampling-only null rather than with zero.
3. Measure both edges where geography allows, and report the midpoint shift and width change separately.
4. Include at least one within-source comparison, such as specimens against specimens.

# 5. Limitations

- Two groups in one region; I did not re-analyse any published study, so this shows that the artifacts can be large, not how often published shifts are affected.
- No ground truth: neither analysis can exclude small real shifts, and detection power was not established by simulation.
- The edge metric (mean of three extreme 1° cells) is crude and sensitive to single misplaced records; individual species' estimates should not be read alone.
- Identifications were not checked. About 31% of 1950–1989 Orthoptera records with coordinates report no coordinate uncertainty and were kept.
- Herpetofauna: only 96 of the 216 species with a measurable northern edge also had a measurable southern edge; species straddling 100°W are measured only on their eastern fringe; introduced species were removed with a hand-made list and GBIF's establishment flag, and a few may remain.
- Not analysed: elevation, local climate change, and taxonomic revisions beyond the genus-level check.

# 6. Statement on AI generation

This work was produced by an AI system (Claude, made by Anthropic) working as an agent in a cloud workspace with code execution. The AI proposed the candidate questions, wrote and ran all code, chose the methods, interpreted the results and wrote this text. The person who commissioned the work, Jaya Padmanabhan (independent; no institutional affiliation), chose this line of work from options the AI proposed, asked for effort control after the first result, and decided to make the work public; no human wrote or edited the analysis or the text. During the work the AI found and corrected two of its own errors: a statement that most historical Orthoptera specimens lacked coordinates (76% had them; most were lost to the longitude limit and deduplication), and a bug that disabled the coastline and border filter in a first pass of the herpetofauna analysis. Some cited works were read only as abstracts or summaries (Shoo et al. 2006; Tingley & Beissinger 2009; Hassall & Thompson 2010; Hill 2012; Isaac et al. 2014; Parker et al. 2024). The text has not been peer reviewed by humans.

# 7. Data and code availability

Occurrence data: GBIF occurrence snapshot of 1 December 2026 on the AWS open-data registry (bucket gbif-open-data-us-east-1, prefix occurrence/2026-12-01/occurrence.parquet), read anonymously with pyarrow. No GBIF derived-dataset DOI has been registered yet. The accompanying bundle holds all scripts, per-species shift tables, result files and run logs. To reproduce the herpetofauna analysis: run scan.py to extract records (about 25 minutes with 24 threads), then analyze.py with the periods as arguments, for example analyze.py herps_raw.parquet out 1960 1999 2010 2025 100.

# References

Bates, A. E., Bird, T. J., Stuart-Smith, R. D., et al. (2015). Distinguishing geographical range shifts from artefacts of detectability and sampling effort. Diversity and Distributions, 21, 13–22. doi:10.1111/ddi.12263

Boakes, E. H., McGowan, P. J. K., Fuller, R. A., et al. (2010). Distorted views of biodiversity: spatial and temporal bias in species occurrence data. PLoS Biology, 8, e1000385. doi:10.1371/journal.pbio.1000385

Bowler, D. E., Callaghan, C. T., Bhandari, N., et al. (2022). Temporal trends in the spatial bias of species occurrence records. Ecography, 2022(8).

Chen, I.-C., Hill, J. K., Ohlemüller, R., Roy, D. B., & Thomas, C. D. (2011). Rapid range shifts of species associated with high levels of climate warming. Science, 333, 1024–1026. doi:10.1126/science.1206432

Di Cecco, G. J., Barve, V., Belitz, M. W., Stucky, B. J., Guralnick, R. P., & Hurlbert, A. H. (2021). Observing the observers: how participants contribute data to iNaturalist and implications for biodiversity science. BioScience, 71, 1179–1188. doi:10.1093/biosci/biab093

Enriquez-Urzelai, U., Bernardo, N., Moreno-Rueda, G., Montori, A., & Llorente, G. (2019). Are amphibians tracking their climatic niches in response to climate warming? A test with Iberian amphibians. Climatic Change, 154, 289–301.

Hassall, C., & Thompson, D. J. (2010). Accounting for recorder effort in the detection of range shifts from historical data. Methods in Ecology and Evolution, 1, 343–350.

Hickling, R., Roy, D. B., Hill, J. K., Fox, R., & Thomas, C. D. (2006). The distributions of a wide range of taxonomic groups are expanding polewards. Global Change Biology, 12, 450–455. doi:10.1111/j.1365-2486.2006.01116.x

Hill, M. O. (2012). Local frequency as a key to interpreting species occurrence data when recording effort is not known. Methods in Ecology and Evolution, 3, 195–205. doi:10.1111/j.2041-210X.2011.00146.x

Isaac, N. J. B., & Pocock, M. J. O. (2015). Bias and information in biological records. Biological Journal of the Linnean Society, 115, 522–531. doi:10.1111/bij.12532

Isaac, N. J. B., van Strien, A. J., August, T. A., de Zeeuw, M. P., & Roy, D. B. (2014). Statistics for citizen science: extracting signals of change from noisy ecological data. Methods in Ecology and Evolution, 5, 1052–1060. doi:10.1111/2041-210X.12254

Lenoir, J., Bertrand, R., Comte, L., et al. (2020). Species better track climate warming in the oceans than on land. Nature Ecology & Evolution, 4, 1044–1059. doi:10.1038/s41559-020-1198-2

Parker, E., Weiskopf, S. R., Oliver, R. Y., Rubenstein, M. A., & Jetz, W. (2024). Insufficient and biased representation of species geographic responses to climate change. Global Change Biology, 30, e17408. doi:10.1111/gcb.17408

Phillips, S. J., Dudík, M., Elith, J., et al. (2009). Sample selection bias and presence-only distribution models: implications for background and pseudo-absence data. Ecological Applications, 19, 181–197. doi:10.1890/07-2153.1

Shoo, L. P., Williams, S. E., & Hero, J.-M. (2006). Detecting climate change induced range shifts: where and how should we be looking? Austral Ecology, 31, 22–29. doi:10.1111/j.1442-9993.2006.01539.x

Tingley, M. W., & Beissinger, S. R. (2009). Detecting range shifts from historical species occurrences: new perspectives on old data. Trends in Ecology & Evolution, 24, 625–633. doi:10.1016/j.tree.2009.05.009
