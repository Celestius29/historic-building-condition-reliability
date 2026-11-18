"""Average the per-seed spur-pruning, calibration and fidelity tables over seeds.

Reads metrics/branch_pruning.csv, metrics/index_calibration.csv and metrics/index_fidelity.csv and writes
metrics/seed_means_pruning.csv, metrics/seed_means_calibration.csv and metrics/seed_means_fidelity.csv
(mean over seeds, number of seeds in n_seeds).

Usage: python seed_means.py [metrics_dir]    (default: ../metrics next to this script)
"""
import sys
from pathlib import Path

import pandas as pd

metrics = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "metrics"

b = pd.read_csv(metrics / "branch_pruning.csv")
p = (b.groupby(["loss", "index", "min_len"])
      .agg(n_seeds=("seed", "nunique"), gt_median=("gt_median", "mean"), spearman=("spearman", "mean"),
           med_rel_err=("med_rel_err", "mean"))
      .reset_index())
p.to_csv(metrics / "seed_means_pruning.csv", index=False, float_format="%.4f", lineterminator="\n")

c = pd.read_csv(metrics / "index_calibration.csv")
q = (c.groupby(["loss", "index"])
      .agg(n_seeds=("seed", "nunique"), factor=("factor", "mean"), bias_raw=("bias_raw", "mean"),
           bias_cal=("bias_cal", "mean"), spread_raw=("spread_raw", "mean"), spread_cal=("spread_cal", "mean"))
      .reset_index())
q.to_csv(metrics / "seed_means_calibration.csv", index=False, float_format="%.4f", lineterminator="\n")

f = pd.read_csv(metrics / "index_fidelity.csv")
r = (f.groupby(["enc", "loss", "index"], sort=False)
      .agg(n_seeds=("seed", "nunique"), n=("n", "mean"), spearman=("spearman", "mean"), med_rel_err=("med_rel_err", "mean"))
      .reset_index())
r.to_csv(metrics / "seed_means_fidelity.csv", index=False, float_format="%.4f", lineterminator="\n")

pd.set_option("display.width", 200)
print(p.round(3).to_string(index=False)); print(q.round(3).to_string(index=False)); print(r.round(3).to_string(index=False))
