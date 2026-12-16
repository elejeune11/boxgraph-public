# Eq. 3 with mu = N, i = K (the all-K+ system, linear driving force), Eq. 2 for N_inf and lambda_N:
#   I = C dV/dt + gL (V - VL) + gK N (V - VK)
#   dN/dt = lambda_N(V) [N_inf(V) - N]
#   N_inf(V) = 1/2 {1 + tanh[(V - V3)/V4]},  lambda_N(V) = lambdabar_N cosh([V - V3]/2V4)
# Units as the paper's list gives them: I uA/cm2, C uF/cm2, g mmho/cm2 (= mS/cm2), V mV, so that
# C dV/dt balances the currents with t in ms; lambdabar_N in s^-1 as listed, used here per ms
# (x 1e-3). Start: V(0) = V0, N(0) = N_inf(V0) (as Fig. 2b states). Returns V at the grid times.
import math

import numpy as np
from scipy.integrate import solve_ivp


def ninf(V, Vh, Vs):
    return 0.5 * (1.0 + math.tanh((V - Vh) / Vs))


def simulate(p, times, rate_per_ms, settings):
    def rhs(t, y):
        V, N = y
        dV = (p["I"] - p["gL"] * (V - p["VL"]) - p["gK"] * N * (V - p["VK"])) / p["C"]
        lam = rate_per_ms * math.cosh((V - p["V3"]) / (2.0 * p["V4"]))
        return [dV, lam * (ninf(V, p["V3"], p["V4"]) - N)]

    ts = np.asarray(times, float)
    order = np.argsort(ts)
    t_eval = np.clip(ts[order], 0.0, None)
    y0 = [p["V0"], ninf(p["V0"], p["V3"], p["V4"])]
    sol = solve_ivp(rhs, [0.0, float(t_eval.max()) + 1e-9], y0, method="LSODA", t_eval=t_eval,
                    rtol=settings["rtol"], atol=1e-10, max_step=settings["max_step"])
    V = np.empty_like(ts)
    V[order] = sol.y[0]
    return {"V": {"x": ts.tolist(), "y": V.tolist()}}


def run(inputs, settings):
    p = {k: v for k, v in inputs.items() if k != "grid"}
    return simulate(p, inputs["grid"]["x"], inputs["lamN"] * 1e-3, settings)
