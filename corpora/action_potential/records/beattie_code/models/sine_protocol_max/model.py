"""Highest potential of the sinusoidal section of Pr7: in the released protocol file, and in the
analytic protocol 1 of MexHH.c (line 144) evaluated on a fine grid (our code)."""
import os

import numpy as np
from scipy.io import loadmat


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no value at {x}")


def run(inputs, settings):
    shift = inputs["shift"]
    t_on = _at(inputs["steps"], settings["sine_on_index"]) + shift      # 3000+shift
    t_off = _at(inputs["steps"], settings["sine_off_index"]) + shift    # 6500+shift
    t = np.arange(t_on, t_off, settings["dt_ms"])
    tt = t - inputs["t0"] - shift
    v = (inputs["V0"] + inputs["A1"] * np.sin(inputs["w1"] * tt) + inputs["A2"] * np.sin(inputs["w2"] * tt)
         + inputs["A3"] * np.sin(inputs["w3"] * tt))
    d = loadmat(os.path.join(os.environ["BOXGRAPH_SOURCE"], "Protocols", "sine_wave_protocol.mat"))
    V = np.ravel([d[k] for k in d if not k.startswith("__")][0]).astype(float)
    k = np.arange(len(V)) * inputs["dt_file"]
    sel = (k >= t_on - 1e-9) & (k < t_off - 1e-9)
    return {"V_max_file": float(np.max(V[sel])), "V_max_mex": float(np.max(v))}
