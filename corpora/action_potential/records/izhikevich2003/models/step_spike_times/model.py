# One neuron of Eqs. (1)-(3), forward Euler with step dt (ms). It starts held at the steady
# potential v_hold (flat before the step, so u = b*v_hold, the fixed point of Eq. (2) whatever
# the holding current), and at t = 0 the current becomes I. Output: the time (ms after the step)
# at which the n-th spike is detected (v >= v_peak), the step at which it is reset.
import math


def run(inputs, settings):
    a, b, c, d = inputs["a"], inputs["b"], inputs["c"], inputs["d"]
    current, vpeak = inputs["I"], inputs["v_peak"]
    k1, k0 = inputs["k1"], inputs["k0"]  # the printed 5 and 140 of Eq. (1)
    n = int(round(inputs["n"]))
    dt, t_max = float(settings["dt"]), float(settings["t_max"])
    v = inputs["v_hold"]
    u = b * v
    count = 0
    for k in range(int(round(t_max / dt)) + 1):
        if v >= vpeak:
            count += 1
            if count == n:
                return {"t_spike": k * dt}
            v, u = c, u + d
        dv = 0.04 * v * v + k1 * v + k0 - u + current
        du = a * (b * v - u)
        v, u = v + dt * dv, u + dt * du
        if not math.isfinite(v):
            return {"t_spike": None}
    return {"t_spike": None}  # fewer than n spikes within t_max
