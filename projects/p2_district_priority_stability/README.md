# Project 2: How steady is a "which old buildings to inspect first" list?

Cities with many old buildings cannot inspect them all at once. A common first step is a **priority list** made from a register: older buildings, timber walls, no cladding and more storeys score higher. This project asks a simple question: **if you build that list slightly differently, or if the register has a few mistakes, how much does the top of the list change?**

> **In plain words:** the full ranking looks fairly steady, but the short list an inspector would actually use is not. Change the weights, the scoring rules or a few register entries and a lot of buildings drop out of the top 10%.

**What the score is, and is not:** it is a *survey prior*, a reasoned first guess about where to look. It is not a condition assessment. There is no record of the real condition of these buildings, so nothing here says which building is actually in bad shape.

## The short version

- **1575 standing buildings** from the Norwegian heritage register (SEFRAK) in central Trondheim.
- **The top 10% list moves a lot.** Its median overlap with the baseline list is 0.596 under random weights, 0.359 under other scoring rules, 0.663 under 10% register errors, and 0.249 when all three are mixed (1 means identical, 0 means no building in common).
- **Only 42 buildings are solid choices.** They are in the top 10% in at least half of 3000 mixed trials. 390 more are "fragile": they make the list only under some choices.
- **Priority buildings sit together.** High-probability buildings form clusters on the map (Moran's I 0.434), so street-by-street planning makes more sense than visiting buildings one by one.
- **Age matters most.** Taking age out of the score changes the top list the most.

## Words used on this page

| Word | Plain meaning |
|------|------|
| Register | A national list of old buildings, filled in by surveyors, with codes for age, wall, cladding and storeys. |
| Top 10% list | The 158 buildings with the highest scores. |
| Spearman correlation | Do two rankings put the buildings in the same order? 1 is the same order. |
| Overlap (Jaccard) | Of the buildings in either of two top lists, how many are in both? 1 is the same list. |
| Top-priority probability | The share of trials in which a building lands in the top 10%. |
| Moran's I | Do nearby buildings have similar values? Above 0 means they cluster. |

## Data

SEFRAK is the Norwegian national register of older buildings, from Riksantikvaren (the Directorate for Cultural Heritage), through its open API. It was compiled by field survey, mostly decades ago, and covers buildings from before 1900. Licence: Norwegian Licence for Open Government Data (NLOD). Attribution: Riksantikvaren. The study area is a rectangle around central Trondheim. The notebook downloads the data. `metrics/summary.json` records the download date (2026-11-16) and the map projection (EPSG:25832).

The extract has 1669 records. 1575 are standing buildings (ruins and removed buildings are dropped). Four coded fields are used: construction period, outer wall type, cladding and number of storeys. Among the standing buildings, wall types are timber 1223, masonry 304, unknown 45 and other 3. Many buildings share exactly the same codes: there are only 181 different combinations for 1575 buildings (`metrics/summary.json`), so no score can tell those buildings apart.

| Field | Missing | Share |
|------|------|------|
| construction period | 49 | 0.031 |
| wall construction | 45 | 0.029 |
| cladding | 39 | 0.025 |
| storeys | 42 | 0.027 |

Source: `metrics/missing_values.csv`.

The per-building tables (`metrics/buildings_scored.csv` and `.gpkg`) include the register's building name (`objektnavn`) and the map coordinates.

## What we did

1. Turned each code into a number from 0 to 1 by a stated rule, and averaged the four with equal weights. This is the **baseline score**. The rules are assumptions made for this study (older, timber, unclad and taller score higher; a missing value gets a neutral number). They are listed in notebook section 3.
2. Took the top 10% of buildings as the priority list: 158 buildings (`metrics/summary.json`).
3. Stress-tested the list four ways and compared each result with the baseline list:
   - **(a) Weights:** 1000 random weight sets.
   - **(b) Rules:** 36 other ways to turn the codes into numbers.
   - **(c) Register errors:** in 5%, 10% or 20% of entries, change a code the way a tired surveyor might (a period one class off, a different wall or cladding type, half a storey).
   - **(d) All together:** random weights, random rules and 10% errors in one trial, 3000 trials.
4. Counted how often each building made the top 10%, and called a building **consistent** (in at least half of the trials), **fragile** (10% to 50%) or **other** (at most 10%).
5. Checked on the map whether high-probability buildings cluster, using Moran statistics (8 nearest neighbours, 999 shuffles) and a 100 m grid.

## Results

Every table is copied from the file named under it.

### 1. How much does the list move?

| Source of change | Trials | Rank agreement, median | Rank agreement, 5th percentile | Top-list overlap, median | Top-list overlap, 5th percentile |
|------|------|------|------|------|------|
| tie-breaking only | 300 | 1.0 | 1.0 | 0.951 | 0.939 |
| (a) weights | 1000 | 0.871 | 0.451 | 0.596 | 0.215 |
| (b) component rules | 36 | 0.757 | 0.203 | 0.359 | 0.044 |
| (c) register errors 5% | 300 | 0.918 | 0.905 | 0.795 | 0.736 |
| (c) register errors 10% | 300 | 0.844 | 0.826 | 0.663 | 0.604 |
| (c) register errors 20% | 300 | 0.719 | 0.698 | 0.505 | 0.45 |
| (d) all together | 3000 | 0.526 | 0.064 | 0.249 | 0.033 |

Source: `metrics/stability_by_source.csv` (same values in `metrics/summary.json`; each single trial is in `metrics/stability_draws.csv`). The "tie-breaking only" row is the floor: many buildings have identical codes, and the random order among them alone already moves the overlap to 0.951.

<p align="center"><img src="figures/fig1_stability.png" width="100%" alt="Stability of the ranking and of the top list"></p>

*Fig 1. (a) Rank agreement and (b) top-list overlap with the baseline for each kind of change. (c) How many buildings have each top-priority probability (log scale).*

> **What this means:** the whole ranking holds up better than the short list. For random weights, the median rank agreement is 0.871 but the median top-list overlap is only 0.596. Rules and weights, which are choices an analyst makes, move the list more than a 5% or 10% rate of register errors.

### 2. Which field drives the ranking?

| Field | Without it: rank agreement | Without it: top overlap | Alone: rank agreement | Alone: top overlap | Different values | Share with the most common value | Spread of scores |
|------|------|------|------|------|------|------|------|
| age | 0.691 | 0.295 | 0.71 | 0.38 | 13 | 0.346 | 0.174 |
| wall | 0.826 | 0.629 | 0.573 | 0.086 | 3 | 0.777 | 0.173 |
| clad | 0.967 | 0.806 | 0.544 | 0.129 | 5 | 0.765 | 0.096 |
| storeys | 0.821 | 0.423 | 0.093 | 0.175 | 7 | 0.496 | 0.205 |

Source: `metrics/drivers.csv` (columns `loo_*` are "without it", `alone_*` are "alone"). Leaving out age changes the top list most (overlap 0.295). Wall and cladding take one single value for more than 0.76 of the buildings, so they cannot separate buildings well.

<p align="center"><img src="figures/fig2_weight_sensitivity.png" width="100%" alt="Top-list overlap against the weight on each field"></p>

*Fig 2. Each dot is one random weight set. Top-list overlap with the baseline against the weight given to (a) age, (b) wall, (c) cladding and (d) storeys. The dotted line is the baseline weight. Overlap drops clearly as the weight on storeys grows.*

### 3. Which buildings are solid, and which are fragile?

| Class | Masonry | Other wall | Timber | Unknown wall |
|------|------|------|------|------|
| consistent | 4 | 0 | 34 | 4 |
| fragile | 138 | 0 | 218 | 34 |
| other | 162 | 3 | 971 | 7 |

Source: `metrics/class_by_wall.csv`. Totals in `metrics/summary.json`: consistent 42, fragile 390, other 1143. The highest top-priority probability is 0.831, and no building reaches 0.90 (`max_p_top`, `n_p_ge_090`). 122 of the 158 buildings in the baseline top list have a top-priority probability below one half (`baseline_top_below_half`).

The register names of the consistent buildings tell a story too: 29 of the 42 contain the word "brygge" (Norwegian for wharf or pier) in `objektnavn` in `metrics/buildings_scored.csv`.

<p align="center"><img src="figures/fig3_maps.png" width="100%" alt="Maps of priority probability and of consistent and fragile buildings"></p>

*Fig 3. (a) Each building coloured by its top-priority probability. (b) Consistent, fragile and other buildings. Data: SEFRAK, Riksantikvaren (NLOD).*

### 4. Do priority buildings cluster?

| Statistic | Value | Where it is in `metrics/summary.json` |
|------|------|------|
| Moran's I, top-priority probability | 0.434 (p 0.001) | `moran_p_top` |
| Moran's I, baseline score | 0.491 (p 0.001) | `moran_score` |
| Local clusters: not significant | 944 | `lisa` |
| Local clusters: low-low | 486 | `lisa` |
| Local clusters: high-high | 145 | `lisa` |

A 100 m grid summary is in `metrics/grid_100m.csv`.

<p align="center"><img src="figures/fig4_clusters.png" width="100%" alt="Local clusters and a 100 metre grid"></p>

*Fig 4. (a) Local clusters: high-high (orange) are high-probability buildings surrounded by high-probability buildings. (b) Mean top-priority probability on a 100 m grid, cells with at least 3 buildings.*

> **What this means:** high-probability buildings are grouped (Moran's I 0.434), so planning by block or street would work.

## Limits you should know about

- The score is a survey prior. There is no condition ground truth, so it is not tested against real damage.
- The scoring rules and the register error rates are assumptions made for this study. The true error rate of SEFRAK for Trondheim is not known here.
- The register gives points, not building outlines, so wall orientation and exposure are not used.
- SEFRAK was compiled by field survey decades ago and does not include buildings from after 1900. Buildings may have been changed or removed since.
- The study area is a rectangle around central Trondheim, not an administrative district.
- The class thresholds (top 10%, half of the trials, 10% of the trials) were chosen after seeing how the probabilities were spread.
- The local cluster counts come from many tests with no correction for multiple testing, so treat them as indicative.
- Trial (d) mixes rules that point in opposite directions (for example timber first and masonry first), so it is a hard test on purpose.

## Run it yourself

CPU only, a few minutes. Open `P2_district_priority_stability.ipynb` in Colab or locally. It installs geopandas, esda and libpysal if they are missing, downloads the register from the Riksantikvaren API and writes the metrics and figures. A later download may differ from the 2026-11-16 extract used here.

Back to the [overview](../../README.md).
