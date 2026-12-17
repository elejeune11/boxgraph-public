"""Adapter: the Table 1 "Fails (%)" of one training schedule, computed as the released notebook
code/report_performances.ipynb computes it (cells 16-17 for MAP, 19-20 for 10 posterior samples): the
share of the released summary-statistic simulations (code/save_sims/*.npz, 23 features per simulation)
whose mean over the features is NaN, i.e. with at least one undefined feature, in percent.

The row of Table 1 is mapped to the notebook's training-schedule key by settings["schedules"]
(row i -> schedules[i-1]); a row with no released file (the prior row) gives None."""
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_FILES = {"map": "highest_posterior_samples_summ_stats_{}.npz",
          "posterior": "posterior_samples_10_random_summ_stats_{}.npz"}


def _source():
    src = os.environ.get("BOXGRAPH_SOURCE")
    if src and os.path.isdir(src):
        return os.path.abspath(src)
    d = _HERE
    for _ in range(10):
        cand = os.path.join(d, "corpus", "action_potential", "code", "bernaerts_code")
        if os.path.isdir(cand):
            return cand
        d = os.path.dirname(d)
    raise FileNotFoundError("bernaerts_code source folder")


def run(inputs, settings):
    row = int(round(inputs["row"]))
    schedules = list(settings["schedules"])
    if not 1 <= row <= len(schedules) or schedules[row - 1] is None:
        return {"fails": None, "n_sims": None}
    path = os.path.join(_source(), "code", "save_sims", _FILES[settings["kind"]].format(schedules[row - 1]))
    if not os.path.isfile(path):
        return {"fails": None, "n_sims": None}
    with np.load(path, allow_pickle=False) as z:
        stats = z["stats"]
    nans = np.isnan(stats.mean(axis=1))
    return {"fails": float(nans.sum() / stats.shape[0] * 100), "n_sims": float(stats.shape[0])}
