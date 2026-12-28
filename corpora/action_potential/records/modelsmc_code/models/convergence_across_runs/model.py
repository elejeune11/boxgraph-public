"""Adapter: the convergence line and band of Fig. 4(a), from the release's summary.csv of the HH ModelSMC runs.

Port of figures/Fig_4_Hodgkin_Huxley/notebooks/base_panels.ipynb, code cell "Panel (a): Convergence"
(cell id cell07-panela): for every run, the running minimum over iterations 0..max_time_step of the
per-iteration minimum of the metric over that iteration's particles (an iteration without a number
keeps the best so far, which starts at inf); then, per iteration, the mean over the runs and the
97.5th and 2.5th percentiles over the runs (numpy linear interpolation). pandas is not installed
here, so the selection by run and iteration is written with the csv module. The single-run ancestry
lines the notebook also draws (plot_trajectories_raw) are not computed."""
import csv
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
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
    path = os.path.join(_source(), settings["folder"], "summary.csv")
    metric = settings.get("metric", "neg_log_marginal_NLE")
    max_t = int(settings.get("max_time_step", 10))
    per_run = {}  # run_id -> iteration -> minimum of the metric over the particles (NaN skipped)
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            d = per_run.setdefault(row["run_id"], {})
            v = _num(row.get(metric))
            if math.isnan(v):
                continue
            it = int(float(row["iteration"]))
            d[it] = min(d.get(it, math.inf), v)
    curves = []
    for rid in sorted(per_run):
        best = math.inf
        curve = []
        for it in range(max_t + 1):
            if it in per_run[rid]:
                best = min(best, per_run[rid][it])
            curve.append(best)
        curves.append(curve)
    curves = np.array(curves)
    x = [float(i) for i in range(max_t + 1)]
    return {"mean": {"x": x, "y": [float(v) for v in np.mean(curves, axis=0)]},
            "band_hi": {"x": x, "y": [float(v) for v in np.percentile(curves, float(settings.get("upper_percentile", 97.5)), axis=0)]},
            "band_lo": {"x": x, "y": [float(v) for v in np.percentile(curves, float(settings.get("lower_percentile", 2.5)), axis=0)]},
            "n_runs": float(len(curves))}
