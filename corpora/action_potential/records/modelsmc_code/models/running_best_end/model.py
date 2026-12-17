"""Adapter: the last point of a running-best median line of Fig. G-4, from the release's summary.csv.

Port of figures/Fig_G4_token_usage_vs_performance/scripts/plotting.py, functions
get_run_metric_and_tokens (lines 80-127), _top_k_median_curve (lines 130-178) and the
running minimum of average_over_top_k_runs_per_iteration (lines 216-246), with TOP_K_RUNS = 10
and METRIC = neg_log_marginal_NLE (lines 26 and 36). pandas is not installed here, so the
groupby over iterations is written with the csv module: per run and iteration the minimum of
the metric over the particles (NaN when none is a number, then inf, as line 114 does), its
running minimum over the iterations, and at each iteration position t the median over the
runs that have a t-th iteration. The bootstrap band is not computed (it does not move the line).
Runs are taken in sorted order (the release: order of first appearance); the median and the
top-k selection do not depend on it."""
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
        x = float(s)
    except (TypeError, ValueError):
        return math.nan
    return x


def run(inputs, settings):
    path = os.path.join(_source(), settings["folder"], "summary.csv")
    metric = settings.get("metric", "neg_log_marginal_NLE")
    token_col = settings.get("token_col", "total_tokens")
    top_k = int(settings.get("top_k", 10))
    per_run = {}  # run_id -> iteration -> [min metric (nan-skipping), tokens]
    with open(path, newline="") as fh:
        for row in csv.DictReader(fh):
            it = int(float(row["iteration"]))
            d = per_run.setdefault(row["run_id"], {})
            v = _num(row.get(metric))
            tok = _num(row.get(token_col))
            if it not in d:
                d[it] = [math.nan, tok]
            if not math.isnan(v):
                cur = d[it][0]
                d[it][0] = v if math.isnan(cur) else min(cur, v)
    runs = []
    for rid in sorted(per_run):
        its = sorted(per_run[rid])
        mv = np.array([math.inf if math.isnan(per_run[rid][i][0]) else per_run[rid][i][0] for i in its])
        runs.append({"running_min": np.minimum.accumulate(mv),
                     "tokens": np.array([per_run[rid][i][1] for i in its])})
    max_iters = max(len(r["running_min"]) for r in runs)
    t = max_iters - 1
    vals = sorted(((r["running_min"][t], r["tokens"][t]) for r in runs if t < len(r["running_min"])),
                  key=lambda x: x[0])[:top_k]
    return {"final": float(np.median([v[0] for v in vals])),
            "final_tokens": float(np.median([v[1] for v in vals])),
            "n_runs_end": float(len(vals)),
            "n_runs": float(len(runs))}
