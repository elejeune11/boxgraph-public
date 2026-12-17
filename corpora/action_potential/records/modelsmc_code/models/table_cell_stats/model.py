"""Adapter: one cell of Table 1 / Table G-1 / Table 2 from the release's recorded results.

Reads <folder>/run_*/<subdir>/<info_file> as tables/Tab_1_main_table/compute_table.py does
(_best_per_run, lines 141-176) and computes the median and the percentile-bootstrap CI of the
median as compute_cell_stats does (lines 179-208).

pandas is not installed here, so the one-row CSV is read with the csv module instead of
pd.read_csv; nothing else changes, except two things that make a build deterministic:
the run folders are taken in sorted order (the release uses os.listdir order) and the
bootstrap generator is seeded with settings["seed"] (the release calls np.random.default_rng()
without a seed, so its CIs change from one call to the next)."""
import csv
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))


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


def _best_per_run(folder, subdir, info_file, metric):
    runs = sorted(c for c in os.listdir(folder) if c.startswith("run_"))
    values = []
    for run in runs:
        path = os.path.join(folder, run, subdir, info_file)
        if not os.path.isfile(path):
            continue
        with open(path, newline="") as fh:
            rows = list(csv.DictReader(fh))
        assert len(rows) == 1
        values.append(float(rows[0][metric]))
    return values


def run(inputs, settings):
    folder = os.path.join(_source(), settings["folder"])
    values = _best_per_run(folder, settings.get("subdir", "best_particle"),
                           settings.get("info_file", "best_particle_info.csv"),
                           settings.get("metric", "neg_log_marginal_NLE"))
    if not values:
        return {"median": None, "ci_lo": None, "ci_hi": None, "n_runs": None}
    median = float(np.median(values))
    alpha = 1.0 - float(settings["ci"]) / 100.0
    n_bootstrap = int(round(settings["n_bootstrap"]))
    rng = np.random.default_rng(int(settings["seed"]))
    boot = np.median(rng.choice(values, size=(n_bootstrap, len(values)), replace=True), axis=1)
    return {"median": median,
            "ci_lo": float(np.quantile(boot, alpha / 2)),
            "ci_hi": float(np.quantile(boot, 1.0 - alpha / 2)),
            "n_runs": float(len(values))}
