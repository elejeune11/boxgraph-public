# The full V, M, N system (Eqs. 1 and 2), linear driving forces. Eq. 1 as printed (p. 3):
#   I = C dV/dt + gL (VL) + gCa M (V - VCa) + gK N (V - VK)
# i.e. a constant leak term gL*VL (leak_printed=True); variants pass leak_printed=False for the
# gL (V - VL) of Eqs. 3 and 9.
#   dM/dt = lambda_M(V) [M_inf(V) - M],  dN/dt = lambda_N(V) [N_inf(V) - N]
#   M_inf = 1/2{1 + tanh[(V - V1)/V2]}, lambda_M = lambdabar_M cosh([V - V1]/2V2), and alike for N with V3, V4
# Units: I uA/cm2, C uF/cm2, g mmho/cm2, V mV (t in ms); lambdabars in s^-1 as listed, used per ms
# (x 1e-3). Start: V(0) = V0 with M and N at their steady states M_inf(V0), N_inf(V0) (the paper's
# "resting potential was taken to be -50 mV"). Returns V at the grid times.
import math

import numpy as np
from scipy.integrate import solve_ivp


def xinf(V, Vh, Vs):
    return 0.5 * (1.0 + math.tanh((V - Vh) / Vs))


def simulate(p, times, factor, settings, leak_printed=True):
    lm, ln = p["lamM"] * factor, p["lamN"] * factor

    def leak(V):
        return p["gL"] * p["VL"] if leak_printed else p["gL"] * (V - p["VL"])

    def rhs(t, y):
        V, M, N = y
        dV = (p["I"] - leak(V) - p["gCa"] * M * (V - p["VCa"]) - p["gK"] * N * (V - p["VK"])) / p["C"]
        dM = lm * math.cosh((V - p["V1"]) / (2.0 * p["V2"])) * (xinf(V, p["V1"], p["V2"]) - M)
        dN = ln * math.cosh((V - p["V3"]) / (2.0 * p["V4"])) * (xinf(V, p["V3"], p["V4"]) - N)
        return [dV, dM, dN]

    ts = np.asarray(times, float)
    order = np.argsort(ts)
    t_eval = np.clip(ts[order], 0.0, None)
    y0 = [p["V0"], xinf(p["V0"], p["V1"], p["V2"]), xinf(p["V0"], p["V3"], p["V4"])]
    sol = solve_ivp(rhs, [0.0, float(t_eval.max()) + 1e-9], y0, method="LSODA", t_eval=t_eval,
                    rtol=settings["rtol"], atol=1e-10, max_step=settings["max_step"])
    V = np.empty_like(ts)
    V[order] = sol.y[0]
    return {"V": {"x": ts.tolist(), "y": V.tolist()}}


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return simulate(p, inputs["grid"]["x"], 1e-3, settings, leak_printed=True)
