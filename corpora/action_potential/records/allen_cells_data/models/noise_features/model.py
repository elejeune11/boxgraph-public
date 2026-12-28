"""The repeats of one noise stimulus ("Noise 1" or "Noise 2") on one released Allen cell: spikes per sweep, rate
at each of the stimulus's three levels, and how well the repeats agree. One run reads one cell's NWB file once.

Our own processing, with the reader and the spike times of long_square_features. The agreement is the explained
variance teeter2018 prints for the data with itself (SI, p. 54): each spike train is convolved with a Gaussian of
s.d. sigma, EV(1, 2) = [var(1) + var(2) - var(1 - 2)] / [var(1) + var(2)] = 2 cov(1, 2) / [var(1) + var(2)],
and EV_D (Eq. 40) is the mean over sweeps of the EV of the sweep with the mean of all sweeps. That mean holds the
sweep itself, so EV_D is above zero even for unrelated trains; the mean EV over pairs of different sweeps is
given beside it. The (co)variances over the stimulus, of length T, are exact sums over pairs of spikes: the
integral of the product of two such Gaussians, a time d apart, is exp(-d^2 / 4 sigma^2) / (2 sigma sqrt(pi)).
"""

import importlib.util
import math
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "allen_long_square_features", Path(__file__).parent.parent / "long_square_features" / "model.py")
_ls = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_ls)


def covariances(trains, sigma, length):
    """The covariance matrix over a time `length` of spike trains convolved with a Gaussian of s.d. `sigma`."""
    def cov(p, q):
        d = np.subtract.outer(np.asarray(p, float), np.asarray(q, float))
        product = float(np.exp(-d ** 2 / (4 * sigma ** 2)).sum()) / (2 * sigma * math.sqrt(math.pi))
        return product / length - len(p) * len(q) / length ** 2

    return np.array([[cov(p, q) for q in trains] for p in trains])


def explained_variance(c12, v1, v2):
    return 2 * c12 / (v1 + v2) if v1 + v2 > 0 else None


def run(inputs, settings):
    rows = []
    for n, v, i, rate in _ls.sweeps_of(inputs["specimen"], inputs["sweeps"]["x"]):
        ms = rate / 1e3
        # the epochs of noise: the runs of non-zero stimulus of at least 1 s (the test pulse is 10 ms)
        epochs = [s for s in _ls.stretches(i, int(rate))]
        spans = [(a / ms, (b + 1) / ms) for a, b in epochs]
        times = [x for x in _ls.spikes_ms(v, rate, settings) if x >= spans[0][0]]
        rows.append({"sweep": n, "amp": float(i[epochs[0][0]:epochs[-1][1] + 1].max()), "n": float(len(times)),
                     "level": [float(i[a:b + 1].mean()) for a, b in epochs],
                     "rates": [1e3 * sum(p <= x < q for x in times) / (q - p) for p, q in spans],
                     "on": sum(q - p for p, q in spans),
                     "train": [x - spans[0][0] for x in times if x < spans[-1][1]],
                     "length": spans[-1][1] - spans[0][0],
                     "n_on": sum(p <= x < q for x in times for p, q in spans)})
    if len({(len(r["level"]), round(r["length"], 3)) for r in rows}) != 1:
        raise ValueError("the sweeps are not repeats of one stimulus")

    c = covariances([r["train"] for r in rows], settings["sigma_ms"], rows[0]["length"])
    m = len(rows)
    with_mean = [explained_variance(float(c[k].mean()), float(c[k, k]), float(c.mean())) for k in range(m)]
    pairs = [explained_variance(float(c[k, j]), float(c[k, k]), float(c[j, j])) for k in range(m) for j in range(k)]
    levels = range(len(rows[0]["level"]))
    rates = [_ls.mean_sd([r["rates"][k] for r in rows]) for k in levels]

    def by_sweep(f):
        return {"x": [r["sweep"] for r in rows], "y": [f(r) for r in rows]}

    return {"amp": by_sweep(lambda r: r["amp"]), "n_spikes": by_sweep(lambda r: r["n"]),
            "rate": by_sweep(lambda r: 1e3 * r["n_on"] / r["on"]),
            "rate_level": {"x": [float(np.mean([r["level"][k] for r in rows])) for k in levels],
                           "y": [y for y, _ in rates], "spread": [s for _, s in rates]},
            "repeats": float(m),
            "ev_data": _ls.mean_sd(with_mean)[0],
            "ev_pairs": _ls.mean_sd(pairs)[0]}
