"""Adapter: the box statistics drawn inside the violins of Fig. 5, from allen_classified.csv.

Port of figures/Fig_5_posterior_mass_analysis/notebooks/plotting.ipynb: cell 2 (neg_nle =
-log_weight; drop particles above Q3 + 3 IQR; drop subtype "unknown"), cell 3 (order_types with
sort_by="family": keep subtypes with at least min_count particles, order them by the family order
_FAMILY_ORDER and, within a family, by median neg_nle; _family maps a subtype to its family) and
cell 5 (SORT_BY = "family", MIN_COUNT = 8). The violins are seaborn violinplot(inner="box"), whose
inner box is the 25th, 50th and 75th percentiles of the data (numpy linear interpolation).
pandas and seaborn are not installed here; the same steps are written with csv and numpy.
Input k is the 1-based position of a subtype on the x axis."""
import csv
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_FILE = "main_results/allen_posterior_mass_analysis/allen_classified.csv"
_FAMILY_ORDER = ["I_M", "base_only", "I_M_plus_I_A", "I_M_plus_I_h", "I_M_plus_I_NaP",
                 "I_M_plus_I_Ks", "I_M_plus_I_bgK"]  # notebook cell 3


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


def _family(ct):
    if ct == "base_only":
        return "base_only"
    for fam in ["I_M_plus_I_NaP", "I_M_plus_I_h", "I_M_plus_I_A", "I_M_plus_I_Ks", "I_M_plus_I_bgK"]:
        if ct.startswith(fam):
            return fam
    if ct.startswith("I_M"):
        return "I_M"
    return ct


def run(inputs, settings):
    with open(os.path.join(_source(), _FILE), newline="") as fh:
        rows = list(csv.DictReader(fh))
    neg = np.array([-float(r["log_weight"]) for r in rows])
    q1, q3 = np.quantile(neg, [0.25, 0.75])
    fence = q3 + float(settings.get("fence_iqr", 3.0)) * (q3 - q1)
    by_type = {}
    for r, v in zip(rows, neg):
        ct = (r["subtype_id"] or "unknown").strip()
        if v <= fence and ct != "unknown":
            by_type.setdefault(ct, []).append(v)
    keep = [ct for ct, vs in by_type.items() if len(vs) >= int(settings.get("min_count", 8))]

    def key(ct):
        fam = _family(ct)
        fi = _FAMILY_ORDER.index(fam) if fam in _FAMILY_ORDER else len(_FAMILY_ORDER)
        return (fi, float(np.median(by_type[ct])))

    order = sorted(sorted(keep), key=key)
    k = int(round(inputs["k"]))
    if not 1 <= k <= len(order):
        return {"median": None, "q1": None, "q3": None, "n": None}
    vs = np.array(by_type[order[k - 1]])
    p25, p50, p75 = np.percentile(vs, [25, 50, 75])
    return {"median": float(p50), "q1": float(p25), "q3": float(p75), "n": float(len(vs))}
