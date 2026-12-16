# The mu at which the stable and unstable asymptotic waveforms of Eq. (25) coincide (Fig. 15).
# For a given mu, the two waveforms are the two ends of the interval of beta whose trajectories
# (Eq. 29 start) escape downward; above the merge both exist, below it neither does.
# Existence is tested on a grid of beta; the merge mu is found by bisection on mu.
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "nagumo1962_asymptotic_wave_eq25", os.path.join(_here, "..", "asymptotic_wave_eq25", "model.py"))
_wave = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_wave)


def _both_exist(mu, eps, s):
    for beta in np.linspace(s["grid_lo"], s["grid_hi"], int(s["n_grid"])):
        if _wave._fate(float(beta), mu, eps, s)[0] == -1:
            return True
    return False


def run(inputs, settings):
    eps = inputs["eps"]
    lo, hi = settings["mu_lo"], settings["mu_hi"]
    if _both_exist(lo, eps, settings) or not _both_exist(hi, eps, settings):
        return {"mu_merge": float("nan")}
    for _ in range(settings["n_bisect"]):
        mid = 0.5 * (lo + hi)
        if _both_exist(mid, eps, settings):
            hi = mid
        else:
            lo = mid
    return {"mu_merge": 0.5 * (lo + hi)}
