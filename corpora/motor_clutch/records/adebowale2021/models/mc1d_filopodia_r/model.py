"""Pearson correlation of filopodia length with lifetime in the 1D Monte Carlo
model (Fig. 6d), over the filopodia of the fast- and slow-relaxing substrates
pooled (Fig. 6d prints one r for both).

Runs the simulation of ../mc1d_migration once with tau_s = tau_fast and once
with tau_s = tau_slow (same settings), and returns the correlation of the
filopodia lengths with their lifetimes.
"""
import importlib.util
import os

import numpy as np

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location(
    "mc1d_migration_model", os.path.join(_here, "..", "mc1d_migration", "model.py"))
_mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mc)


def run(inputs, settings):
    life, length = [], []
    for tau in (inputs["tau_fast"], inputs["tau_slow"]):
        p = dict(inputs)
        p["tau_s"] = tau
        _, _, fl, fn, _ = _mc.simulate(p, settings)
        life += list(fl)
        length += list(fn)
    if len(life) < 3:
        return {"r": float("nan")}
    return {"r": float(np.corrcoef(np.array(life), np.array(length))[0, 1])}
