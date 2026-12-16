# First-latency distribution of the Fig. 7 model: from equilibrium at the holding voltage, a step to V;
# the probability that the first opening has happened by time t is 1 - (probability of being still in
# a closed state of C1..C14 with O made absorbing). Cf is reachable only through O.
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location(
    "colemoore_fig17_model", Path(__file__).resolve().parent.parent / "colemoore_fig17" / "model.py")
_K = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_K)


def run(inputs, settings):
    nC = len(_K.STATES) - 2  # C1..C14
    p0 = _K.equilibrium(_K.qmatrix(inputs, inputs["V_hold"]))[:nC]
    p0 = p0 / p0.sum()
    Q = _K.qmatrix(inputs, inputs["V"])[:nC, :nC]  # leaving to O is lost from the closed block
    pr = _K.Propagator(Q, p0)
    t = inputs["t"] * 1e-3  # ms -> s
    return {"F": float(1.0 - np.sum(pr.p(t)))}
