"""Adapter: the median proportion of the target model per iteration of Fig. 2 (LLM-free experiment),
from the release's main_results/LLM-free_example/{summary.csv, GMM_idx_distribution.csv}.

Port of figures/Fig_2_ModelSMC_validation_no_LLM/scripts/plotting.py: build_run_id_to_gt_idx
(lines 382-402: the target index of a run is task.gt_GMM_configuration_index in its config) and
plot_gmm_correct_idx_distribution (lines 200-303: relative occurrence = counts(idx=gt) / sum of all
counts of the row; at each iteration the median over the runs of that target). The bootstrap band
is not computed (it does not move the median line). pandas is not installed here; the same steps
are written with csv, ast and numpy. The config of a run is parsed at its first row only (the
release parses every row and checks they agree)."""
import ast
import csv
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_DIR = "main_results/LLM-free_example"
csv.field_size_limit(1 << 30)


def _source():
    src = os.environ.get("BOXGRAPH_SOURCE")
    if src and os.path.isdir(src):
        return os.path.abspath(src)
    d = _HERE
    for _ in range(10):
        cand = os.path.join(d, "corpus", "action_potential", "code", "modelsmc_code")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise FileNotFoundError("modelsmc_code source folder")


def run(inputs, settings):
    src = os.path.join(_source(), _DIR)
    gt_of = {}
    with open(os.path.join(src, "summary.csv"), newline="") as fh:
        for row in csv.DictReader(fh):
            rid = row["run_id"]
            if rid not in gt_of:
                gt_of[rid] = int(ast.literal_eval(row["config"])["task"]["gt_GMM_configuration_index"])
    gt = int(settings["target"])
    col = f"counts(idx={gt})"
    per_itr = {}
    with open(os.path.join(src, "GMM_idx_distribution.csv"), newline="") as fh:
        rd = csv.DictReader(fh)
        count_cols = [c for c in rd.fieldnames if c.startswith("counts(idx=")]
        for row in rd:
            if gt_of.get(row["run_id"]) != gt:
                continue
            total = sum(float(row[c]) for c in count_cols)
            share = float(row[col]) / total if total else float("nan")
            per_itr.setdefault(int(float(row["itr"])), []).append(share)
    itrs = sorted(per_itr)
    return {"share": {"x": [float(i) for i in itrs], "y": [float(np.median(per_itr[i])) for i in itrs]},
            "n_runs": float(sum(1 for g in gt_of.values() if g == gt))}
