# p_O of Eqs. A.2-A.10 (p. 86) t ms after a step from the steady state at Vh to V. The state equations and rates are those of
# vb_peak_ina; they are linear with constant coefficients during the step, so they are solved with a matrix exponential.
import importlib.util
from pathlib import Path

import numpy as np
from scipy.linalg import expm

_s = importlib.util.spec_from_file_location("clay2005_vb", Path(__file__).parent.parent / "vb_peak_ina" / "model.py")
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)


def open_probability(inputs, printed):
    # NaVB also reads the constants of the current, which play no part here
    na = B.NaVB(dict(inputs, gNa=0.0, ENa=0.0, kTq=1.0), printed)
    V = inputs["V"]
    const = np.array(na.deriv(V, [0.0] * 8))
    M = np.zeros((9, 9))                    # dq/dt = M q + const, with a ninth component held at one
    M[:8, 8] = const
    for k in range(8):
        e = [0.0] * 8
        e[k] = 1.0
        M[:8, k] = np.array(na.deriv(V, e)) - const
    q = expm(M * inputs["t"]) @ np.array(na.steady(inputs["Vh"]) + [1.0])
    return {"P_O": float(q[7])}


def run(inputs, settings):
    return open_probability(inputs, True)
