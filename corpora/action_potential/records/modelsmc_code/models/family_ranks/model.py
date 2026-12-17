"""Adapter: the within-seed family ranks of Fig. F-2 from allen_classified.csv.

Port of figures/Fig_F2_cross_seed_rank_stability/notebooks/plotting.ipynb, cells 2 and 4:
neg_nle = -log_weight; drop particles above the upper Tukey fence Q3 + 3 IQR of neg_nle over all
particles (pandas quantile = numpy linear interpolation); drop subtype "unknown"; per seed and
family the minimum neg_nle; rank the families within each seed (1 = lowest; method "min" for
ties; a family absent from a seed gets the rank after the present ones, na_option "bottom").
pandas is not installed here; the same steps are written with csv and numpy.
Returns the rank of settings["family"] in each seed as a curve over the seed, and the number of
seeds in which it ranks first."""
import csv
import math
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_FILE = "main_results/allen_posterior_mass_analysis/allen_classified.csv"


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


def _rows():
    with open(os.path.join(_source(), _FILE), newline="") as fh:
        return list(csv.DictReader(fh))


def run(inputs, settings):
    k = float(settings.get("fence_iqr", 3.0))
    rows = _rows()
    neg = np.array([-float(r["log_weight"]) for r in rows])
    q1, q3 = np.quantile(neg, [0.25, 0.75])
    fence = q3 + k * (q3 - q1)
    best = {}  # (seed, family) -> min neg_nle
    for r, v in zip(rows, neg):
        sub = (r["subtype_id"] or "unknown").strip()
        if not v <= fence or sub == "unknown":
            continue
        fam = r["family_id"]
        if fam == "unknown":
            continue
        key = (int(r["seed"]), fam)
        best[key] = min(best.get(key, math.inf), v)
    seeds = sorted({s for s, _ in best})
    fams = sorted({f for _, f in best})
    target = settings["family"]
    ranks = []
    for s in seeds:
        present = {f: best[(s, f)] for f in fams if (s, f) in best}
        if target in present:
            rank = 1 + sum(v < present[target] for v in present.values())
        else:
            rank = len(present) + 1
        ranks.append(float(rank))
    return {"rank": {"x": [float(s) for s in seeds], "y": ranks},
            "n_first": float(sum(r == 1 for r in ranks))}
