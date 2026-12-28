"""Adapter: the single LLM-free run of Fig. G-3(b) and (c), from the release's
main_results/LLM-free_example/{summary.csv, GMM_idx_distribution.csv}.

(b) Port of figures/Fig_G3_appendix_ModelSMC_validation_no_LLM/scripts/correct_idx_distribution_single_run.py
(lines 94-95: both files are cut to the one run_id, default on line 83), which then calls the Fig. 2
function plot_gmm_correct_idx_distribution: share = counts(idx=gt) / sum of all counts of the row, gt
being task.gt_GMM_configuration_index of the run's config; with one run the median is that run's value.
(c) Port of notebooks/panel_ess.ipynb (cell 3, file lines 41-53; cell 4, lines 74-88): per iteration the
first recorded value of the column ess; the first iteration's entry is dropped (ess[1:]) and the rest is
drawn against 0, 1, 2, ...; the threshold line is method.ess_threshold * method.particle_pool_size of the
run's config. pandas is not installed here; the same steps are written with csv and ast."""
import ast
import csv
import math
import os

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


def _num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return math.nan


def run(inputs, settings):
    src = os.path.join(_source(), _DIR)
    rid = settings["run_id"]
    config = None
    ess_first = {}  # iteration -> first recorded ess of that iteration
    with open(os.path.join(src, "summary.csv"), newline="") as fh:
        for row in csv.DictReader(fh):
            if row["run_id"] != rid:
                continue
            if config is None:
                config = ast.literal_eval(row["config"])
            it = int(float(row["iteration"]))
            if it not in ess_first:
                ess_first[it] = _num(row.get("ess"))
    gt = int(config["task"]["gt_GMM_configuration_index"])
    ess = [ess_first[i] for i in sorted(ess_first)][1:]
    threshold = config["method"]["ess_threshold"] * config["method"]["particle_pool_size"]
    col = f"counts(idx={gt})"
    share = {}
    with open(os.path.join(src, "GMM_idx_distribution.csv"), newline="") as fh:
        rd = csv.DictReader(fh)
        count_cols = [c for c in rd.fieldnames if c.startswith("counts(idx=")]
        for row in rd:
            if row["run_id"] != rid:
                continue
            total = sum(float(row[c]) for c in count_cols)
            share[int(float(row["itr"]))] = float(row[col]) / total if total else None
    itrs = sorted(share)
    pts = [(float(i), v) for i, v in enumerate(ess) if not math.isnan(v)]
    return {"share": {"x": [float(i) for i in itrs], "y": [share[i] for i in itrs]},
            "ess": {"x": [p[0] for p in pts], "y": [p[1] for p in pts]},
            "ess_threshold": float(threshold),
            "target": float(gt)}
