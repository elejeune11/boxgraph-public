"""Normalised peak tail-current I-V under the steady-activation protocol (Pr3): our port of
PlottingSteadyActivationPeakCurrentCurves4.m lines 85, 182-236 and 294 (and of
PlottingSteadyActivationPeakCurrentCurves7b.m lines 79-116, 189-191, which do the same per cell),
with the simulation of SimulatingData.m / MexHH.c (../trace_error/_hh.py)."""
import importlib.util
import os

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("beattie_code_hh", os.path.join(_HERE, "..", "trace_error", "_hh.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)


def _at(curve, x):
    for xi, yi in zip(curve["x"], curve["y"]):
        if abs(xi - x) < 1e-9:
            return yi
    raise ValueError(f"no value at {x}")


def run(inputs, settings):
    cell = H.whole(inputs["cell"], "cell number")
    ref = settings["exp_ref"] if settings.get("exp_ref") else H.exp_ref_of(cell)
    temp = _at(inputs["T"], cell)
    consts = (inputs["R"], inputs["F"], inputs["K_i"], inputs["K_o"])
    I = H.current(H.ml_params(ref), "steady_activation", temp, consts)
    i0, i1, n = (H.whole(inputs[k], k) for k in ("i_first", "i_last", "n_sweep"))
    pairs = sorted(zip(inputs["V_steps"]["x"], inputs["V_steps"]["y"]))
    S = []
    for i, _ in enumerate(pairs, start=1):
        D = I[i0 + n * (i - 1) - 1: i1 + n * (i - 1)]       # D = I(56292+(82580*(i-1)):57292+82580*(i-1))
        s = float(np.max(np.abs(D)))                         # S(i) = max(abs(D))
        if float(np.min(D)) == -s:                           # if min(D) == -S(i), S(i) = -S(i)
            s = -s
        S.append(s)
    S = np.array(S)
    y = S / np.max(S)                                        # S./max(S)
    return {"I_norm": {"x": [float(v) for _, v in pairs], "y": [float(v) for v in y]}}
