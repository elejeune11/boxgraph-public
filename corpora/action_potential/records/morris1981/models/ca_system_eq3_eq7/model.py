# Eq. 3 with mu = M, i = Ca and the nonlinear Ca++ driving force of Eqs. 6-7 (the all-Ca++ system):
#   I = C dV/dt + gL (V - VL) + ICa,   ICa = -gCa* M R(V, [Ca]i, [Ca]o)                    (Eq. 6)
#   R = V {1 - ([Ca]i/[Ca]o) exp(V/12.5)} / [1 - exp(V/12.5)]                              (Eq. 7)
#   dM/dt = lambda_M(V) [M_inf(V) - M],  M_inf = 1/2{1 + tanh[(V - V1)/V2]},
#   lambda_M = lambdabar_M cosh([V - V1]/2V2)                                                (Eq. 2)
# Units: I uA/cm2, C uF/cm2, g mmho/cm2, V mV (t in ms); lambdabar_M in s^-1 as listed, used per ms
# (x 1e-3). Start: V(0) = V0, M(0) = M_inf(V0) (as Fig. 3b states). Returns V at the grid times.
# `sign` is the sign of gCa* M R in ICa: -1 as printed in Eq. 6.
import math

import numpy as np
from scipy.integrate import solve_ivp


def xinf(V, Vh, Vs):
    return 0.5 * (1.0 + math.tanh((V - Vh) / Vs))


def drive(V, ci, co):
    """Eq. 7; continuous at V = 0, where V / (1 - exp(V/12.5)) -> -12.5."""
    x = V / 12.5
    f = -12.5 * (1.0 - x / 2.0) if abs(x) < 1e-8 else V / (-math.expm1(x))
    return f * (1.0 - (ci / co) * math.exp(x))


def simulate(p, times, rate_per_ms, sign, settings):
    def rhs(t, y):
        V, M = y
        ica = sign * p["gCa"] * M * drive(V, p["Ci"], p["Co"])
        dV = (p["I"] - p["gL"] * (V - p["VL"]) - ica) / p["C"]
        lam = rate_per_ms * math.cosh((V - p["V1"]) / (2.0 * p["V2"]))
        return [dV, lam * (xinf(V, p["V1"], p["V2"]) - M)]

    ts = np.asarray(times, float)
    order = np.argsort(ts)
    t_eval = np.clip(ts[order], 0.0, None)
    y0 = [p["V0"], xinf(p["V0"], p["V1"], p["V2"])]
    sol = solve_ivp(rhs, [0.0, float(t_eval.max()) + 1e-9], y0, method="LSODA", t_eval=t_eval,
                    rtol=settings["rtol"], atol=1e-10, max_step=settings["max_step"])
    V = np.empty_like(ts)
    V[order] = sol.y[0]
    return {"V": {"x": ts.tolist(), "y": V.tolist()}}


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return simulate(p, inputs["grid"]["x"], inputs["lamM"] * 1e-3, -1.0, settings)
