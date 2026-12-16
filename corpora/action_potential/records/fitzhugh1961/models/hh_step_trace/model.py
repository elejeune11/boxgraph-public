# The Hodgkin-Huxley (1952) membrane equations (space-clamped), in their own convention:
# V is the displacement from rest in mV with depolarization negative, the applied current I is
# in uA/cm2 with cathodal (inward, depolarizing) current negative, as in FitzHugh's Fig. 12.
# FitzHugh does not print the equations; he cites HH (1952) and his T&P paper (FitzHugh 1960).
# The constants below are HH's (J. Physiol. 117, 500, Eqs. 26 and the standard constants),
# rates at 6.3 degC scaled by 3**((T - 6.3)/10).
# Run from rest (V = 0, m, h, n at their resting values) with the current step at t = 0;
# returns V at the time positions of the curve `grid`.
import math

import numpy as np
from scipy.integrate import solve_ivp

C_M = 1.0                                   # uF/cm2
G_NA, G_K, G_L = 120.0, 36.0, 0.3           # mS/cm2
V_NA, V_K, V_L = -115.0, 12.0, -10.613      # mV, HH convention


def _xm1(x):
    """x / (exp(x) - 1), continuous at 0."""
    return 1.0 - x / 2.0 if abs(x) < 1e-6 else x / math.expm1(x)


def rates(V):
    am = _xm1((V + 25.0) / 10.0)            # 0.1 (V+25) / (exp((V+25)/10) - 1)
    bm = 4.0 * math.exp(V / 18.0)
    ah = 0.07 * math.exp(V / 20.0)
    bh = 1.0 / (math.exp((V + 30.0) / 10.0) + 1.0)
    an = 0.1 * _xm1((V + 10.0) / 10.0)      # 0.01 (V+10) / (exp((V+10)/10) - 1)
    bn = 0.125 * math.exp(V / 80.0)
    return am, bm, ah, bh, an, bn


def resting_state():
    am, bm, ah, bh, an, bn = rates(0.0)
    return [0.0, am / (am + bm), ah / (ah + bh), an / (an + bn)]


def rhs(t, s, current, phi):
    V, m, h, n = s
    am, bm, ah, bh, an, bn = rates(V)
    i_ion = G_NA * m ** 3 * h * (V - V_NA) + G_K * n ** 4 * (V - V_K) + G_L * (V - V_L)
    return [(current - i_ion) / C_M,
            phi * (am * (1.0 - m) - bm * m),
            phi * (ah * (1.0 - h) - bh * h),
            phi * (an * (1.0 - n) - bn * n)]


def simulate(s0, current, temp, t_end, max_step, t_eval=None):
    phi = 3.0 ** ((temp - 6.3) / 10.0)
    return solve_ivp(rhs, [0.0, t_end], s0, args=(current, phi), method="LSODA", max_step=max_step,
                     rtol=1e-8, atol=1e-10, t_eval=t_eval, dense_output=False)


def run(inputs, settings):
    ts = np.array(inputs["grid"]["x"], float)
    order = np.argsort(ts)
    t_eval = ts[order]
    sol = simulate(resting_state(), inputs["I"], inputs["T"], float(max(t_eval.max(), 0.0)) + 1e-9,
                   settings["max_step"], t_eval=np.clip(t_eval, 0.0, None))
    V = np.empty_like(ts)
    V[order] = sol.y[0]
    return {"V": {"x": ts.tolist(), "y": V.tolist()}}
