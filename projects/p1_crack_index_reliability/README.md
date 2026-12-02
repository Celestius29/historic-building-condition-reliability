# Project 1: Can we trust crack measurements made by a computer?

A computer can draw a crack outline on a photo. Engineers then measure that outline: how long the crack is, how wide, how much of the surface it covers, how much it branches. **This project asks how far those measurements can be trusted**, and whether we can put an honest error bar on each one.

> **In plain words:** a model that draws cracks well (an overlap score of about 0.70) can still give you shaky numbers. Some measurements hold up well, some do not, and error bars built on one material can break on another.

All lengths and widths here are in **pixels**, not millimetres. This is an evaluation study. It does not propose a new model.

## The short version

- **Three measurements are reliable on average.** Length density, mean width and area ratio match the hand-drawn masks well (rank agreement 0.78 to 0.82).
- **Three are not.** Branch counts, junction counts and tortuosity (how winding a crack is) agree much less (about 0.63, 0.63 and 0.50).
- **Many "missing branches" are not the model's fault.** Hand-drawn masks leave tiny side spurs. Trim the spurs and the branch undercount mostly disappears.
- **One simple correction does not fix the bias.** It helped for length density and made width and area slightly worse.
- **The models can warn you when they are unsure.** When a small group of models disagrees about an image, that image's measurements tend to be wrong. This held for all three encoders tested.
- **A popular benchmark split was leaking.** Photos from the same source sat on both sides of the training and validation split. We fixed this first (see Data).
- **Error bars made on concrete and asphalt break on brick walls.** A fixed-width bar covered only 0.74 of length density on masonry. A bar that widens when the models disagree covered 0.959. Many masonry images failed outright, and repairing the bars with about 50 masonry examples gives wide intervals.

## Words used on this page

| Word | Plain meaning |
|------|------|
| IoU, Dice | Scores for how well the drawn crack overlaps the true crack. 1 is perfect, 0 is no overlap. |
| Index | A number measured from a crack outline, such as length or width. |
| Spearman correlation (rho) | Do the computer's numbers rank the images in the same order as the true numbers? 1 is the same order, 0 is no relation. |
| Bias | Is the computer too high or too low on average? Negative means too low. |
| Ensemble | Several models (and flipped copies of the image) asked the same question. Their disagreement is the **spread**. |
| 90% interval | An error bar that should contain the true value about 9 times out of 10. **Coverage** is how often it really does. |
| Spur | A short side stub on a thinned crack line. |

## Data

Nothing here is redistributed as raw data. You download the datasets yourself.

**DeepCrack** (asphalt and concrete): 300 training and 237 test images with hand-drawn crack masks. Download: https://github.com/yhlleo/DeepCrack (non-commercial research and education only; Liu et al., Neurocomputing 2019, doi 10.1016/j.neucom.2019.01.036).

Many file names look like `11289-6.jpg`, which suggests several crops cut from one photo. If crops of one photo end up on both sides of a split, scores look better than they are. We checked and found three problems:

| pair | shared source ids | images affected in first | images affected in second | size first | size second |
|------|------|------|------|------|------|
| random train / random val | 27 | 131 | 45 | 240 | 60 |
| official train / official test | 3 | 12 | 19 | 300 | 237 |
| grouped train / grouped val | 0 | 0 | 0 | 228 | 59 |
| grouped train+val / official test | 0 | 0 | 0 | 287 | 237 |

Source: `metrics/split_overlap.csv`.

1. A random validation split shares source photos with training (first row).
2. The official train and test folders share source photos (second row).
3. One train image and one test image, 11158 and 11216, are near-duplicates with correlation 0.997 (`metrics/summary.json`, key `split`).

The fix: group images by source photo and drop 13 training images. The final split is **228 train, 59 validation, 237 test**, with no shared sources. Source ids come from file names, so they are a good guess, not a certainty.

<p align="center"><img src="figures/figS1_train_test_overlap_examples.png" width="60%" alt="Examples of train and test overlap"></p>

*Fig S1. Left: a near-duplicate pair. Right: two images with the same file name in train and test. Images from DeepCrack (Liu et al. 2019).*

**Masonry** (brick and mortar walls): 240 patches of 224 x 224 pixels with hand-drawn masks, a subset of the dataset of Dais, Bal and Smyrou (2021, Automation in Construction), taken from the authors' repository. The notebook output counts 76 source ids among the 240 patches. We never train on these. They only test whether the results carry over to a different material. The image licence of that repository is not stated, so check it before reusing the images.

## What we did

1. Trained U-Net crack models with three different encoders (ResNet34, ResNet50, MiT-B2), with and without a loss term that protects thin connected lines (clDice). Three random seeds each, 40 epochs. The best checkpoint is picked on the validation set and the test set is used once.
2. Thinned each crack to a one-pixel line (a skeleton) and measured it: length, length density, mean width, area ratio, tortuosity, branch count, junction count. The code is in `src/morphology/indices.py` and is tested on synthetic shapes in `tests/`.
3. Compared the measurements from predicted masks with those from the hand-drawn masks.
4. Asked six versions of each image (three seeds, original and flipped) and used their disagreement as a warning signal.
5. Built 90% error bars with split conformal prediction: measure the errors on a calibration set, then use a suitable error size as the half-width of the bar. We tried four variants: `plain` (same width for every image), `norm` (wider when the models disagree), `norm_sel` and `binned` (separate width per disagreement third).
6. Applied the DeepCrack error bars unchanged to the masonry patches, then repaired them with 20 or 50 masonry examples.

## Results

Every table is copied from the file named under it. Headline tables use the ResNet34 encoder. The other encoders are in the CSV files.

### 1. The models draw cracks well enough, and the split fix barely changes the test score

| encoder | loss | val IoU | test IoU | test Dice |
|------|------|------|------|------|
| mit_b2 | bce_dice_cldice | 0.697 (0.018) | 0.721 (0.007) | 0.828 (0.006) |
| resnet34 | bce_dice | 0.724 (0.001) | 0.704 (0.01) | 0.807 (0.012) |
| resnet34 | bce_dice_cldice | 0.728 (0.009) | 0.703 (0.001) | 0.806 (0.002) |
| resnet50 | bce_dice_cldice | 0.73 (0.004) | 0.703 (0.005) | 0.808 (0.005) |

Source: `metrics/segmentation_summary.csv` (mean and standard deviation over 3 seeds). `metrics/split_effect_on_segmentation.csv` compares these runs with the earlier leaky random split. The validation images differ between the two splits, so compare the validation columns only loosely.

<p align="center"><img src="figures/fig1_segmentation_grouped_split.png" width="90%" alt="Segmentation scores"></p>

> **What this means:** the three encoders land close together on the test set (about 0.70 IoU, MiT-B2 a little higher). Differences of about 0.01 are within noise with three seeds.

### 2. Which measurements match the hand-drawn masks?

| index | rho, bce_dice | bias, bce_dice | rho, bce_dice_cldice | bias, bce_dice_cldice |
|------|------|------|------|------|
| length_px | 0.814 | -0.033 | 0.824 | -0.043 |
| density | 0.814 | -0.033 | 0.824 | -0.043 |
| mean_width_px | 0.792 | -0.009 | 0.785 | 0.012 |
| area_ratio | 0.782 | -0.070 | 0.782 | -0.064 |
| n_branches | 0.625 | -0.197 | 0.627 | -0.387 |
| n_junctions | 0.628 | -0.174 | 0.627 | -0.374 |
| tortuosity | 0.482 | 0.006 | 0.496 | 0.006 |

Source: `metrics/seed_means_fidelity.csv`, made from `metrics/index_fidelity.csv` by `scripts/seed_means.py`. rho is the rank agreement; bias is the median relative error, `(computer - truth) / truth`. `length_px` and `density` have identical values because the image size is fixed.

<p align="center"><img src="figures/fig2_index_fidelity.png" width="90%" alt="Index fidelity"></p>

> **What this means:** length density, mean width and area ratio agree well (rho 0.78 to 0.82, `metrics/summary.json`, key `fidelity_rho`). Branch counts, junction counts and tortuosity agree much less.

### 3. Are the missing branches the model's fault? Mostly no

Hand-drawn masks leave short side spurs on the thinned line. We removed spurs shorter than `min_len` pixels from both the true and the predicted lines.

| loss | index | min_len | gt_median | spearman | med_rel_err |
|------|------|------|------|------|------|
| bce_dice | n_branches | 0 | 21.0 | 0.6251 | -0.1968 |
| bce_dice | n_branches | 10 | 13.0 | 0.6514 | -0.0598 |
| bce_dice | n_branches | 20 | 10.0 | 0.6386 | 0.0597 |
| bce_dice | n_junctions | 0 | 8.0 | 0.6280 | -0.1738 |
| bce_dice | n_junctions | 10 | 4.0 | 0.6501 | 0.0192 |
| bce_dice | n_junctions | 20 | 2.0 | 0.6352 | 0.0611 |
| bce_dice_cldice | n_branches | 0 | 21.0 | 0.6266 | -0.3866 |
| bce_dice_cldice | n_branches | 10 | 13.0 | 0.6557 | -0.2371 |
| bce_dice_cldice | n_branches | 20 | 10.0 | 0.6437 | -0.1550 |
| bce_dice_cldice | n_junctions | 0 | 8.0 | 0.6270 | -0.3743 |
| bce_dice_cldice | n_junctions | 10 | 4.0 | 0.6614 | 0.0000 |
| bce_dice_cldice | n_junctions | 20 | 2.0 | 0.6483 | 0.0000 |

Source: `metrics/seed_means_pruning.csv`, made from `metrics/branch_pruning.csv` (mean over 3 seeds).

<p align="center"><img src="figures/fig3_spur_pruning.png" width="80%" alt="Spur pruning"></p>

> **What this means:** the median branch count in the true masks falls from 21 to 10 once spurs are trimmed, and the bias of the BCE+Dice model moves from negative to about zero. The rank agreement stays between 0.625 and 0.661, so branch counts remain a weak per-image number either way. The clDice models keep a larger negative branch bias at every trimming length.

### 4. Does one correction factor remove the bias?

We fitted one multiplying factor per index on the validation set and applied it to the test set.

| loss | index | factor | bias_raw | bias_cal | spread_raw | spread_cal |
|------|------|------|------|------|------|------|
| bce_dice | area_ratio | 0.976 | -0.070 | -0.093 | 1.244 | 1.211 |
| bce_dice | density | 1.031 | -0.033 | -0.003 | 0.932 | 0.961 |
| bce_dice | mean_width_px | 0.906 | -0.009 | -0.102 | 0.950 | 0.859 |
| bce_dice_cldice | area_ratio | 0.989 | -0.064 | -0.074 | 1.100 | 1.088 |
| bce_dice_cldice | density | 1.029 | -0.043 | -0.015 | 0.807 | 0.830 |
| bce_dice_cldice | mean_width_px | 0.920 | 0.012 | -0.069 | 0.935 | 0.859 |

Source: `metrics/seed_means_calibration.csv`, made from `metrics/index_calibration.csv` (mean over 3 seeds).

<p align="center"><img src="figures/fig4_global_calibration.png" width="85%" alt="Global correction"></p>

> **What this means:** the correction reduced the bias for length density and increased it for area ratio and mean width. The spread of per-image error changed by between -0.091 and +0.029. A single global factor is not the answer. Per-image error bars are the better tool.

### 5. Can the models warn us when they are unsure?

Error here is `|log(computer / truth)|`. `err_lowest40_spread` is the error of the 40% of images where the models disagree least; `err_random40` is the same for a random 40%. `rho_spread_error` is how well disagreement ranks the errors.

| encoder | index | n | err_single | err_ensemble | rho_spread_error | err_lowest40_spread | err_random40 |
|------|------|------|------|------|------|------|------|
| resnet34 | density | 229 | 0.101 | 0.111 | 0.423 | 0.07 | 0.11 |
| resnet34 | mean_width_px | 229 | 0.143 | 0.148 | 0.35 | 0.114 | 0.149 |
| resnet34 | area_ratio | 229 | 0.146 | 0.149 | 0.49 | 0.102 | 0.147 |
| resnet50 | density | 233 | 0.104 | 0.099 | 0.467 | 0.059 | 0.097 |
| resnet50 | mean_width_px | 233 | 0.124 | 0.139 | 0.361 | 0.109 | 0.137 |
| resnet50 | area_ratio | 233 | 0.156 | 0.146 | 0.532 | 0.085 | 0.149 |
| mit_b2 | density | 237 | 0.117 | 0.107 | 0.372 | 0.071 | 0.11 |
| mit_b2 | mean_width_px | 237 | 0.188 | 0.187 | 0.232 | 0.157 | 0.191 |
| mit_b2 | area_ratio | 237 | 0.152 | 0.144 | 0.42 | 0.094 | 0.144 |

Source: `metrics/reliability_by_encoder.csv`.

<p align="center"><img src="figures/fig5_risk_coverage.png" width="90%" alt="Risk and coverage"></p>

> **What this means:** the correlation is positive for every encoder and index (0.35 to 0.49 for ResNet34), and in all nine rows the images where the models agree have lower error than a random pick. Averaging the models into one answer does not lower ResNet34's error. The value is in the warning, not in the average.

### 6. Error bars on DeepCrack, by how much the models disagree

Target coverage is 0.90. `cov_low`, `cov_mid` and `cov_high` are the coverage in the third of images with the lowest, middle and highest disagreement. `w_low` and `w_high` are the median bar widths (log units) in the lowest and highest thirds.

| index | method | cov | cov_low | cov_mid | cov_high | w_low | w_high |
|------|------|------|------|------|------|------|------|
| density | plain | 0.905 | 0.997 | 0.959 | 0.768 | 0.893 | 0.893 |
| density | norm | 0.906 | 0.838 | 0.912 | 0.967 | 0.313 | 1.421 |
| density | norm_sel | 0.919 | 0.917 | 0.924 | 0.914 | 0.471 | 1.139 |
| density | binned | 0.936 | 0.941 | 0.935 | 0.930 | 0.528 | 1.503 |
| mean_width_px | plain | 0.904 | 0.950 | 0.949 | 0.816 | 1.217 | 1.217 |
| mean_width_px | norm | 0.912 | 0.871 | 0.900 | 0.961 | 0.566 | 1.699 |
| mean_width_px | norm_sel | 0.925 | 0.913 | 0.923 | 0.937 | 0.817 | 1.712 |
| mean_width_px | binned | 0.926 | 0.925 | 0.930 | 0.921 | 1.033 | 1.633 |
| area_ratio | plain | 0.898 | 0.998 | 0.934 | 0.769 | 1.362 | 1.362 |
| area_ratio | norm | 0.907 | 0.879 | 0.898 | 0.939 | 0.487 | 2.155 |
| area_ratio | norm_sel | 0.922 | 0.947 | 0.909 | 0.908 | 0.670 | 1.862 |
| area_ratio | binned | 0.925 | 0.933 | 0.924 | 0.918 | 0.541 | 2.211 |

Source: `metrics/conformal_deepcrack.csv`.

<p align="center"><img src="figures/fig6_conformal_by_spread_tercile.png" width="90%" alt="Coverage by disagreement third"></p>

> **What this means:** overall coverage is between 0.898 and 0.936 for every variant. The fixed-width `plain` bar is too generous for easy images and too tight for hard ones. `norm` reverses that imbalance, and `norm_sel` and `binned` give the most even coverage.

### 7. Do the error bars survive a change of material? (brick and mortar)

The bars were fitted on DeepCrack only. `ok` means the models produced a usable crack, `unstable` means some of the six versions found no crack, and `miss` means the models found no crack where the truth has one.

| encoder | scale | ok | unstable | miss | IoU masonry | IoU DeepCrack |
|------|------|------|------|------|------|------|
| resnet34 | 1 | 169 | 32 | 39 | 0.474 | 0.708 |
| resnet34 | 2 | 212 | 22 | 6 | 0.511 | 0.708 |
| resnet50 | 1 | 145 | 45 | 50 | 0.414 | 0.712 |
| resnet50 | 2 | 205 | 24 | 11 | 0.45 | 0.712 |
| mit_b2 | 1 | 219 | 10 | 11 | 0.577 | 0.73 |
| mit_b2 | 2 | 238 | 1 | 1 | 0.587 | 0.73 |

Source: `shift_status` in `metrics/summary.json` (same values in `metrics/shift_segmentation.csv`).

Coverage of the 90% bars on masonry, ResNet34, plain and norm variants. `cov` counts only the `ok` patches. `cov_incl_fail` counts every other patch as not covered.

| scale | index | method | n_ok | cov | ci_lo | ci_hi | cov_incl_fail |
|------|------|------|------|------|------|------|------|
| 1 | density | plain | 169 | 0.74 | 0.671 | 0.808 | 0.521 |
| 1 | density | norm | 169 | 0.959 | 0.921 | 0.989 | 0.675 |
| 1 | mean_width_px | plain | 169 | 0.941 | 0.896 | 0.977 | 0.662 |
| 1 | mean_width_px | norm | 169 | 0.935 | 0.885 | 0.973 | 0.658 |
| 1 | area_ratio | plain | 169 | 0.817 | 0.747 | 0.878 | 0.575 |
| 1 | area_ratio | norm | 169 | 0.935 | 0.884 | 0.972 | 0.658 |
| 2 | density | plain | 212 | 0.623 | 0.519 | 0.705 | 0.55 |
| 2 | density | norm | 212 | 0.91 | 0.865 | 0.947 | 0.804 |
| 2 | mean_width_px | plain | 212 | 0.892 | 0.835 | 0.932 | 0.788 |
| 2 | mean_width_px | norm | 212 | 0.948 | 0.901 | 0.979 | 0.838 |
| 2 | area_ratio | plain | 212 | 0.745 | 0.683 | 0.804 | 0.658 |
| 2 | area_ratio | norm | 212 | 0.939 | 0.892 | 0.974 | 0.829 |

Source: `metrics/shift_conformal.csv` (all encoders and the other two variants are in the file).

<p align="center"><img src="figures/fig7_coverage_under_shift.png" width="100%" alt="Coverage on DeepCrack and on masonry"></p>

*Fig 7. Blue: DeepCrack. Orange: masonry, usable images only. Yellow: masonry, counting failures as misses. Green: masonry after repairing the bars with about 50 masonry images. The black line is the 0.90 target.*

Here are masonry examples, from a good case to a total miss:

<p align="center"><img src="figures/fig8_masonry_qualitative.png" width="70%" alt="Masonry examples"></p>

*Fig 8. Masonry images and annotations from Dais, Bal and Smyrou (2021). Columns: image, hand-drawn mask, ensemble prediction, error map. Orange marks false alarms and blue marks missed crack.*

> **What this means:** the fixed-width bar covered 0.74 of length density on masonry, while the disagreement-scaled one covered 0.959. The ensemble disagreed 4.327 times as much on masonry as on DeepCrack for length density at scale 1 (`spread_ratio`), so a disagreement-based bar widens when it should. Counting failed patches, coverage at scale 1 is only 0.521 to 0.675 for these variants.

### 8. Repairing the bars with a few masonry examples

Coverage after refitting the bar on `n_cal` labelled masonry patches (mean and standard deviation over repeats). ResNet34, scale 1.

| index | method | n_cal | cov | cov_sd | w_med |
|------|------|------|------|------|------|
| density | plain | 20 | 0.948 | 0.056 | 2.451 |
| density | plain | 50 | 0.921 | 0.046 | 1.934 |
| density | norm | 20 | 0.96 | 0.042 | 2.233 |
| density | norm | 50 | 0.929 | 0.047 | 1.491 |
| mean_width_px | plain | 20 | 0.947 | 0.054 | 1.52 |
| mean_width_px | plain | 50 | 0.926 | 0.048 | 1.16 |
| mean_width_px | norm | 20 | 0.945 | 0.057 | 2.095 |
| mean_width_px | norm | 50 | 0.921 | 0.053 | 1.45 |
| area_ratio | plain | 20 | 0.956 | 0.049 | 3.17 |
| area_ratio | plain | 50 | 0.926 | 0.042 | 2.461 |
| area_ratio | norm | 20 | 0.944 | 0.062 | 2.872 |
| area_ratio | norm | 50 | 0.922 | 0.057 | 1.969 |

Source: `metrics/shift_recalibration.csv`.

> **What this means:** with 50 masonry patches the coverage is 0.921 to 0.929 for these rows, close to the 0.90 target. The cost is width. `w_med` is the full bar width in log units, so the bar runs from the prediction divided by `exp(w_med / 2)` to the prediction multiplied by it. For the 50-patch rows that factor is 1.8 (`w_med` 1.16) to 3.4 (`w_med` 2.461). Coverage comes back, but the answer is a wide range.

### 9. An experimental combined score

We also combined length density, mean width and area ratio into one number between 0 and 1, called D, and put error bars on it. **This score is an experiment. It is not checked against any engineering standard or expert rating.** The table only shows how often the bars hold and how wide they are.

| way of building the interval | coverage on DeepCrack | typical width on DeepCrack | coverage on masonry | typical width on masonry |
|------|------|------|------|------|
| direct_plain | 0.903 | 0.418 | 0.817 | 0.392 |
| direct_norm | 0.911 | 0.253 | 0.899 | 0.645 |
| direct_binned | 0.93 | 0.356 | 0.876 | 0.619 |
| propagated | 0.999 | 0.58 | 0.982 | 0.917 |

Sources: `metrics/damage_conformal_deepcrack.csv` and `metrics/damage_conformal_shift.csv`. Masonry coverage here counts only patches with a usable prediction.

<p align="center"><img src="figures/fig9_damage_indicator.png" width="90%" alt="Combined score"></p>

*Fig 9. (a) Combined score from true masks against ensemble masks, with illustrative 90% bars. (b) Coverage and width of four ways to build the bar. (c) How much the ranking changes under random weights.*

## New experiments (December 2026)

Four further experiments, run with `P1_revision_runs.ipynb`. **No model was retrained.** The notebook loads the nine clDice checkpoints from sections 1 to 9 (three encoders, three seeds) and only runs them on images. New tables start with `rev2_` or `control_`, and the per-image tables start with `ens_rev2_` or `ens_control224_`. No earlier table was changed.

The run used a different machine from sections 1 to 9: an NVIDIA RTX 5070 Laptop GPU, Python 3.12, torch 2.11.0 (CUDA 12.8) and segmentation-models-pytorch 0.6.0. All versions are in `metrics/rev2_versions.json`.

### 10. Does the new machine give the same answers?

The DeepCrack test set and the masonry patches were run again at their original size and compared image by image with the tables behind sections 5 to 7. `same_status` is the share of images whose status (`ok`, `unstable`, `miss`) did not change. `max_dlog` is the largest change in any single image, `|log(new / old)|`. `share_changed` is the share of images whose value changed at all.

| domain | encoder | n | same_status | ok old / new | IoU old / new | max_dlog density / width / area | share_changed density / width / area |
|------|------|------|------|------|------|------|------|
| deepcrack | resnet34 | 237 | 1.0 | 229 / 229 | 0.7085 / 0.7084 | 0.0102 / 0.0204 / 0.0011 | 0.149 / 0.524 / 0.651 |
| deepcrack | resnet50 | 237 | 1.0 | 233 / 233 | 0.7116 / 0.7116 | 0.0061 / 0.0046 / 0.0018 | 0.086 / 0.305 / 0.348 |
| deepcrack | mit_b2 | 237 | 1.0 | 237 / 237 | 0.7298 / 0.7298 | 0.0059 / 0.0047 / 0.0018 | 0.055 / 0.295 / 0.371 |
| masonry | resnet34 | 240 | 1.0 | 169 / 169 | 0.4743 / 0.4743 | 0.0291 / 0.0261 / 0.0030 | 0.065 / 0.213 / 0.272 |
| masonry | resnet50 | 240 | 1.0 | 145 / 145 | 0.4139 / 0.4140 | 0.0172 / 0.0132 / 0.0059 | 0.048 / 0.186 / 0.221 |
| masonry | mit_b2 | 240 | 1.0 | 219 / 219 | 0.5772 / 0.5772 | 0.0321 / 0.0098 / 0.0021 | 0.050 / 0.087 / 0.151 |

Source: `metrics/rev2_reproduction.csv`.

> **What the numbers show:** every image kept its status, and IoU moved by at most 0.0001. Many images changed slightly in width and area (up to 65% of images), but the largest change in any single image was 0.032 on the log scale.

### 11. Control: the material, or the patch size and scale?

On masonry, material and image scale change at the same time (see Limits). To separate them, DeepCrack test images were shrunk by one factor, so that their median hand-drawn crack width matches the masonry set, and cut into 224 x 224 patches like the masonry patches. The median widths were 7.09 px on DeepCrack and 6.59 px on masonry, so the factor was 0.930. This gave 441 patches containing a crack, from 59 source photos. These **control patches** have the masonry geometry but the DeepCrack material.

| encoder | n | ok | unstable | miss | IoU control | IoU full DeepCrack | IoU masonry | median crack width control (px) | median crack width masonry (px) |
|------|------|------|------|------|------|------|------|------|------|
| resnet34 | 441 | 401 | 17 | 23 | 0.688 | 0.708 | 0.474 | 6.409 | 6.593 |
| resnet50 | 441 | 401 | 17 | 23 | 0.691 | 0.712 | 0.414 | 6.409 | 6.593 |
| mit_b2 | 441 | 430 | 2 | 9 | 0.705 | 0.730 | 0.577 | 6.409 | 6.593 |

Source: `metrics/control_segmentation.csv`.

Coverage of the fixed-width (`plain`) 90% bars, target 0.90:

- `full → control`: fitted on full DeepCrack images, tested on control patches cut from *other* source photos (300 splits by source photo).
- `full → masonry`: the section 7 result, repeated for comparison.
- `control → masonry`: fitted on all control patches, tested on masonry.

| encoder | index | full → control | full → masonry | control → masonry |
|------|------|------|------|------|
| resnet34 | density | 0.894 | 0.740 | 0.751 |
| resnet34 | mean_width_px | 0.921 | 0.941 | 0.905 |
| resnet34 | area_ratio | 0.910 | 0.817 | 0.757 |
| resnet50 | density | 0.908 | 0.738 | 0.738 |
| resnet50 | mean_width_px | 0.918 | 0.931 | 0.834 |
| resnet50 | area_ratio | 0.918 | 0.807 | 0.745 |
| mit_b2 | density | 0.888 | 0.776 | 0.781 |
| mit_b2 | mean_width_px | 0.877 | 0.895 | 0.909 |
| mit_b2 | area_ratio | 0.898 | 0.813 | 0.817 |

All four kinds of bar for ResNet34. `cov_sd` is the standard deviation over the 300 splits, `ci` is the 95% interval, and `w` is the median bar width in log units.

| index | method | cov full → control | cov_sd | w | cov control → masonry | ci | w |
|------|------|------|------|------|------|------|------|
| density | plain | 0.894 | 0.054 | 0.897 | 0.751 | 0.685 to 0.816 | 0.880 |
| density | norm | 0.918 | 0.035 | 0.708 | 0.953 | 0.912 to 0.984 | 2.162 |
| density | norm_sel | 0.922 | 0.040 | 0.708 | 0.929 | 0.883 to 0.967 | 1.500 |
| density | binned | 0.929 | 0.034 | 0.780 | 0.840 | 0.781 to 0.896 | 1.430 |
| mean_width_px | plain | 0.921 | 0.058 | 1.250 | 0.905 | 0.857 to 0.948 | 1.018 |
| mean_width_px | norm | 0.918 | 0.053 | 0.959 | 0.929 | 0.877 to 0.968 | 1.497 |
| mean_width_px | norm_sel | 0.935 | 0.050 | 1.081 | 0.917 | 0.856 to 0.962 | 1.114 |
| mean_width_px | binned | 0.943 | 0.040 | 1.367 | 0.923 | 0.865 to 0.965 | 1.352 |
| area_ratio | plain | 0.910 | 0.058 | 1.417 | 0.757 | 0.679 to 0.827 | 1.071 |
| area_ratio | norm | 0.928 | 0.036 | 0.920 | 0.923 | 0.864 to 0.967 | 1.983 |
| area_ratio | norm_sel | 0.930 | 0.046 | 0.933 | 0.864 | 0.794 to 0.920 | 1.258 |
| area_ratio | binned | 0.924 | 0.042 | 1.303 | 0.882 | 0.823 to 0.927 | 2.135 |

Source: `metrics/control_conformal.csv` (all encoders, plus the error and disagreement ratios for each set).

> **What the numbers show:** the fixed-width bar fitted on full DeepCrack images kept between 0.877 and 0.921 on the control patches, for all encoders and indices. Fitted on the control patches and tested on masonry, it covered 0.738 to 0.909. The notebook states how to read this: if `full → control` stays near 0.90 for the plain bar, patch size and scale are not the cause of the masonry loss.

### 12. Do pixel-level uncertainty scores predict measurement error better than model disagreement?

Section 5 used `u`, the disagreement between the six model versions on the measured value itself. The scores below come instead from the six probability maps, inside the crack region (the ensemble mask widened by 3 pixels): `ent_crack` is the mean entropy of the averaged map, `mi_crack` is the mutual information between the six maps, and `var_crack` is the mean pixel variance. `ent_img` is the mean entropy over the whole image.

`rho` is the rank correlation between score and error, with a 95% bootstrap interval over source photos. `err_low40` is the median error of the 40% of images with the lowest score. `err_all` is the median error of all images: 0.111, 0.148 and 0.149 on DeepCrack and 0.179, 0.157 and 0.196 on masonry, for density, mean width and area ratio. ResNet34, usable images only.

| domain | index | score | n | rho | 95% interval | err_low40 |
|------|------|------|------|------|------|------|
| deepcrack | density | u (disagreement) | 229 | 0.424 | 0.269 to 0.554 | 0.070 |
| deepcrack | density | ent_img | 229 | 0.387 | 0.179 to 0.573 | 0.062 |
| deepcrack | density | ent_crack | 229 | 0.410 | 0.225 to 0.574 | 0.082 |
| deepcrack | density | mi_crack | 229 | 0.475 | 0.312 to 0.617 | 0.064 |
| deepcrack | density | var_crack | 229 | 0.481 | 0.321 to 0.623 | 0.064 |
| deepcrack | mean_width_px | u (disagreement) | 229 | 0.351 | 0.187 to 0.494 | 0.118 |
| deepcrack | mean_width_px | ent_img | 229 | 0.287 | 0.116 to 0.439 | 0.120 |
| deepcrack | mean_width_px | ent_crack | 229 | 0.368 | 0.183 to 0.523 | 0.121 |
| deepcrack | mean_width_px | mi_crack | 229 | 0.415 | 0.251 to 0.550 | 0.101 |
| deepcrack | mean_width_px | var_crack | 229 | 0.421 | 0.260 to 0.556 | 0.101 |
| deepcrack | area_ratio | u (disagreement) | 229 | 0.490 | 0.318 to 0.621 | 0.101 |
| deepcrack | area_ratio | ent_img | 229 | 0.388 | 0.222 to 0.543 | 0.109 |
| deepcrack | area_ratio | ent_crack | 229 | 0.631 | 0.500 to 0.730 | 0.075 |
| deepcrack | area_ratio | mi_crack | 229 | 0.599 | 0.455 to 0.710 | 0.074 |
| deepcrack | area_ratio | var_crack | 229 | 0.605 | 0.462 to 0.716 | 0.073 |
| masonry | density | u (disagreement) | 169 | 0.519 | 0.388 to 0.636 | 0.088 |
| masonry | density | ent_img | 169 | 0.261 | 0.086 to 0.435 | 0.114 |
| masonry | density | ent_crack | 169 | 0.526 | 0.400 to 0.617 | 0.081 |
| masonry | density | mi_crack | 169 | 0.505 | 0.383 to 0.596 | 0.084 |
| masonry | density | var_crack | 169 | 0.510 | 0.391 to 0.601 | 0.084 |
| masonry | mean_width_px | u (disagreement) | 169 | 0.140 | -0.038 to 0.312 | 0.130 |
| masonry | mean_width_px | ent_img | 169 | 0.030 | -0.179 to 0.228 | 0.147 |
| masonry | mean_width_px | ent_crack | 169 | 0.202 | -0.036 to 0.396 | 0.098 |
| masonry | mean_width_px | mi_crack | 169 | 0.160 | -0.073 to 0.362 | 0.113 |
| masonry | mean_width_px | var_crack | 169 | 0.165 | -0.078 to 0.366 | 0.113 |
| masonry | area_ratio | u (disagreement) | 169 | 0.391 | 0.213 to 0.538 | 0.119 |
| masonry | area_ratio | ent_img | 169 | 0.051 | -0.161 to 0.246 | 0.180 |
| masonry | area_ratio | ent_crack | 169 | 0.397 | 0.201 to 0.554 | 0.119 |
| masonry | area_ratio | mi_crack | 169 | 0.350 | 0.172 to 0.500 | 0.119 |
| masonry | area_ratio | var_crack | 169 | 0.356 | 0.178 to 0.501 | 0.119 |

Source: `metrics/rev2_prob_uncertainty.csv` (ResNet50 and MiT-B2 are in the file).

> **What the numbers show:** on DeepCrack area ratio, the crack-region scores reach rho 0.599 to 0.631, against 0.490 for `u`. On masonry mean width, every score has a 95% interval that includes zero.

### 13. The same DeepCrack images at other sizes

Each test image, and its hand-drawn mask, was resized to 0.5, 0.75 and 1.5 times its size and shown to the same models. The material does not change, so any change in the results comes from scale alone. Error bars were fitted on half the source photos at the original size (scale 1.00) and tested on the other half at the new size (300 splits). ResNet34:

| scale | ok | unstable | miss | IoU | median crack width (px) | err density | err width | err area | cov plain density | cov plain width | cov plain area | cov norm density | cov norm width | cov norm area |
|------|------|------|------|------|------|------|------|------|------|------|------|------|------|------|
| 0.50 | 233 | 1 | 3 | 0.724 | 3.725 | 0.074 | 0.164 | 0.108 | 0.947 | 0.928 | 0.921 | 0.918 | 0.888 | 0.915 |
| 0.75 | 230 | 4 | 3 | 0.727 | 5.475 | 0.078 | 0.152 | 0.119 | 0.934 | 0.933 | 0.931 | 0.881 | 0.908 | 0.932 |
| 1.00 | 229 | 4 | 4 | 0.708 | 7.092 | 0.111 | 0.148 | 0.149 | 0.905 | 0.904 | 0.898 | 0.906 | 0.912 | 0.907 |
| 1.50 | 233 | 1 | 3 | 0.721 | 10.937 | 0.107 | 0.138 | 0.130 | 0.893 | 0.912 | 0.902 | 0.929 | 0.921 | 0.950 |

Source: `metrics/rev2_multires.csv` (ResNet50, MiT-B2, bar widths and rank correlations are in the file).

> **What the numbers show:** across a threefold range of crack width (3.7 to 10.9 px), ResNet34 IoU stayed between 0.708 and 0.727, and the plain-bar coverage between 0.893 and 0.947. For MiT-B2 at scale 0.5, the mean-width error rose to 0.280, from 0.187 at scale 1.00.

## Limits you should know about

- Everything is in pixels. Nothing is calibrated to millimetres, and the masonry patches have an unknown real-world scale.
- The masonry set is small: 240 patches from 76 source ids (a guess from file names). Many patches got no usable prediction, and the coverage numbers there have wide confidence intervals.
- Material and resolution change together between DeepCrack and masonry. A control that matches the pixel scale is in section 11, and a test of scale alone is in section 13.
- Three seeds and 237 test images: differences of about 0.01 IoU are within noise.
- Ground truth masks are used as given, from a single annotator, with no measure of annotator disagreement.
- Models were trained on DeepCrack only.
- The combined score D is not tested against anything outside this study.

## Run it yourself

1. Download DeepCrack (see Data) and the masonry subset. Neither is stored here.
2. Open `P1_crack_index_reliability.ipynb` on a Colab T4. The first code cell has `SMOKE = False`, which runs the full study: 12 training runs (4 configurations, 3 seeds, 40 epochs) plus all analyses. Set `SMOKE = True` for a ten-minute dry run with meaningless numbers. After a Colab runtime reset, the setup cell installs `segmentation-models-pytorch` with `--no-deps` so Colab's CUDA build of torch is not replaced.
3. `python scripts/seed_means.py` rewrites the three `seed_means_*.csv` tables from the per-seed files.
4. `pytest` from the repository root tests the index code.
5. For sections 10 to 13, open `P1_revision_runs.ipynb`. It needs no training. It loads the nine `Unet_*_bce_dice_cldice_s*.pt` checkpoints from step 2 (kept out of git) and the `ens_deepcrack_test_*`, `ens_masonry_x1_*` and `shift_conformal.csv` tables from `metrics/`. On Colab it reads them from Drive. To run locally, set `LOCAL_BASE` and `LOCAL_DATA` in the first cell. The saved copy was run locally in about 25 minutes, so its outputs show local paths.

The saved notebook outputs are the record of the run that produced `metrics/`. The other tables in `metrics/` are intermediate outputs of the notebook.

Back to the [overview](../../README.md).
