# historic-building-condition-reliability

### Can we trust what a computer says about cracks and old buildings?

Computers can now draw cracks on photos and rank buildings for inspection. Before anyone relies on those outputs, we should know **how much of them is solid and how much is fragile**. This repository holds two finished studies that test exactly that: one at the scale of a single crack, one at the scale of a whole city district.

<p align="center">
  <img src="projects/p1_crack_index_reliability/figures/fig7_coverage_under_shift.png" width="100%" alt="Error bar coverage on concrete and on brick">
</p>

<p align="center"><em>Error bars that work on concrete (blue) break on brick walls (yellow and orange), and can be repaired with a few labelled examples (green). The black line is the 90% target. Details in Project 1.</em></p>

---

## At a glance

| | Project 1: Cracks | Project 2: A district |
|---|---|---|
| **Question** | If a model draws cracks well, can we trust the length, width and branching measured from its drawing? | If we rank old buildings for inspection, how steady is the top of the list? |
| **Data** | DeepCrack (concrete, asphalt) and 240 masonry patches | 1575 buildings from the Norwegian heritage register, central Trondheim |
| **Status** | Done | Done |
| **Read more** | [projects/p1_crack_index_reliability](projects/p1_crack_index_reliability/README.md) | [projects/p2_district_priority_stability](projects/p2_district_priority_stability/README.md) |

---

## Project 1: How far can crack measurements be trusted?

A crack model can score a good 0.70 on overlap and still give shaky numbers. We measured how shaky, and which numbers are safe.

- **Safe on average:** crack length density, width and covered area match hand-drawn outlines well (rank agreement 0.78 to 0.82).
- **Not safe:** branch counts, junction counts and how winding a crack is (agreement about 0.63, 0.63 and 0.50).
- **Mostly not the model's fault:** hand-drawn outlines leave tiny side spurs. Trim them and the "missing branches" mostly vanish.
- **The models can say when they are unsure.** When several models disagree about an image, its measurements are likely wrong (agreement between disagreement and error 0.35 to 0.49).
- **Honest error bars need care.** On 240 brick-wall patches, a fixed-width 90% error bar covered only 0.74 of length density. A bar that widens when the models disagree covered 0.96. Fixing the bars with about 50 brick examples brings coverage back to about 0.92, but the bars then stretch by a factor of 1.8 to 3.4.
- **We also found a leak.** A common way of splitting DeepCrack puts photos from the same source on both sides, so the first scores looked better than they were. We fixed the split before anything else.
- **New experiments (December 2026):** a check that a second machine reproduces the results, a control that matches the pixel scale of DeepCrack to the brick patches, probability-based uncertainty scores, and the same DeepCrack images at four sizes. No retraining. See sections 10 to 13 of [Project 1](projects/p1_crack_index_reliability/README.md#new-experiments-december-2026).

<p align="center">
  <img src="projects/p1_crack_index_reliability/figures/fig8_masonry_qualitative.png" width="60%" alt="Brick wall examples: image, hand-drawn crack, model prediction, error map">
</p>

<p align="center"><em>Brick wall examples, from a good case to a total miss. Left to right: photo, hand-drawn crack, model prediction, errors.</em></p>

Numbers come from `metrics/summary.json`, `metrics/shift_conformal.csv` and `metrics/shift_recalibration.csv` in the project folder.

## Project 2: How steady is an inspection priority list?

Cities can build a quick "inspect these first" list from a register of old buildings. We tested how much that list changes when you score slightly differently or when the register has mistakes.

- **1575 buildings** from the Norwegian heritage register (SEFRAK), central Trondheim.
- **The short list is shaky.** The top 10% keeps a median overlap of 0.60 with the baseline when the weights change, 0.36 when the scoring rules change, 0.66 when 10% of register entries are wrong, and 0.25 when all of this happens together (1 means the same list).
- **Only 42 buildings are solid picks.** They are in the top 10% in at least half of 3000 mixed trials.
- **Priority buildings cluster on the map** (Moran's I 0.43), so planning by street or block is realistic.
- **The score is a first guess about where to look, not a damage measurement.** There is no real condition data to check it against.

<p align="center">
  <img src="projects/p2_district_priority_stability/figures/fig3_maps.png" width="100%" alt="Map of Trondheim: priority probability and solid versus fragile buildings">
</p>

<p align="center"><em>Left: how often each building lands in the top 10%. Right: solid picks (dark orange), fragile picks (orange) and the rest (grey).</em></p>

Numbers come from `metrics/summary.json` and `metrics/stability_by_source.csv` in the project folder.

---

## What is in this repository

```
projects/
  p1_crack_index_reliability/       notebook, metrics (CSV, JSON), figures, README
  p2_district_priority_stability/   notebook, metrics (CSV, JSON, GeoPackage), figures, README
src/morphology/                     the crack measurement code used in Project 1
tests/                              checks of that code on synthetic cracks
datasets/                           how to download DeepCrack (no data stored here)
archive/                            an early study with a leaky split, kept for the record
figures/ATTRIBUTION.md              who owns which images
```

Each project folder is self-contained. Every table in a project README is copied from a file in its `metrics/` folder, and the file is named under the table.

## Try it

```bash
pip install -r requirements.txt
pytest                      # checks the crack measurement code
```

The notebooks run on Colab. Project 1 needs a GPU (a free Colab T4 works). Project 2 needs only a CPU and takes a few minutes. Each project README says how.

## Data and licences

The code is under the MIT licence (see `LICENSE`). **No dataset is stored here.** You download each one from its owner.

| Data | Owner | Terms |
|------|------|------|
| DeepCrack | Liu et al., Neurocomputing 2019, doi 10.1016/j.neucom.2019.01.036 | Non-commercial research and education only. A few example crops appear in figures with attribution. |
| Masonry crack patches | Dais, Bal and Smyrou, Automation in Construction, 2021 | The image licence is not stated. One figure shows a few examples. Check before reusing them. |
| SEFRAK register | Riksantikvaren (Norwegian Directorate for Cultural Heritage) | Norwegian Licence for Open Government Data (NLOD). The Project 2 tables are derived from it and keep the attribution. |

See [figures/ATTRIBUTION.md](figures/ATTRIBUTION.md) for the full list of images that contain dataset material.

## Manuscript

A manuscript for Project 1 is in preparation.

## Honest limits

- Crack sizes are in pixels, not millimetres.
- The brick wall set is small (240 patches).
- The district score has no real condition data behind it.
- We did not test whether pixel scale or material causes the drop on brick walls. The matched-scale control has not been run.

Each project README has the full list.
