# The V,N reduced system (Eq. 9): M at its steady state M_inf(V), linear driving forces:
#   I = C dV/dt + gL (V - VL) + gCa M_inf(V) (V - VCa) + gK N (V - VK)
#   dN/dt = lambda_N(V) (N_inf(V) - N)
#   M_inf, N_inf, lambda_N as in Eq. 2
# Units: I uA/cm2, C uF/cm2, g mmho/cm2, V mV (t in ms); lambdabar_N in s^-1 as listed, used per ms
# (x 1e-3). Start: V(0) = V0, N(0) = N_inf(V0). Returns V at the grid times.
import math

import numpy as np
from scipy.integrate import solve_ivp


def xinf(V, Vh, Vs):
    return 0.5 * (1.0 + math.tanh((V - Vh) / Vs))


def simulate(p, times, factor, settings):
    ln = p["lamN"] * factor

    def rhs(t, y):
        V, N = y
        dV = (p["I"] - p["gL"] * (V - p["VL"]) - p["gCa"] * xinf(V, p["V1"], p["V2"]) * (V - p["VCa"])
              - p["gK"] * N * (V - p["VK"])) / p["C"]
        dN = ln * math.cosh((V - p["V3"]) / (2.0 * p["V4"])) * (xinf(V, p["V3"], p["V4"]) - N)
        return [dV, dN]

    ts = np.asarray(times, float)
    order = np.argsort(ts)
    t_eval = np.clip(ts[order], 0.0, None)
    y0 = [p["V0"], xinf(p["V0"], p["V3"], p["V4"])]
    sol = solve_ivp(rhs, [0.0, float(t_eval.max()) + 1e-9], y0, method="LSODA", t_eval=t_eval,
                    rtol=settings["rtol"], atol=1e-10, max_step=settings["max_step"])
    V = np.empty_like(ts)
    V[order] = sol.y[0]
    return {"V": {"x": ts.tolist(), "y": V.tolist()}}


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return simulate(p, inputs["grid"]["x"], 1e-3, settings)
