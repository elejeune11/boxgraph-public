# One neuron of Eqs. (1)-(3), forward Euler with step dt (ms), held at v_hold before the step
# (u = b*v_hold) and under current I from t = 0. Output: v (mV) at time t after the step, taken at
# the nearest integration step (after any reset at that step).
import math


def run(inputs, settings):
    a, b, c, d = inputs["a"], inputs["b"], inputs["c"], inputs["d"]
    current, vpeak = inputs["I"], inputs["v_peak"]
    k1, k0 = inputs["k1"], inputs["k0"]  # the printed 5 and 140 of Eq. (1)
    dt = float(settings["dt"])
    k_end = int(round(inputs["t"] / dt))
    v = inputs["v_hold"]
    u = b * v
    for k in range(k_end + 1):
        if v >= vpeak:
            v, u = c, u + d
        if k == k_end:
            return {"v": v}
        dv = 0.04 * v * v + k1 * v + k0 - u + current
        du = a * (b * v - u)
        v, u = v + dt * dv, u + dt * du
        if not math.isfinite(v):
            return {"v": None}
    return {"v": None}
