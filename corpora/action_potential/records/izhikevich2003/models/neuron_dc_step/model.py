# One neuron of Eqs. (1)-(3), forward Euler with step dt (ms), starting at rest (I = 0)
# and stepped to the input I at t = 0. v in mV, t in ms.
import math


def run(inputs, settings):
    a, b, c, d = inputs["a"], inputs["b"], inputs["c"], inputs["d"]
    current, vpeak = inputs["I"], inputs["v_peak"]
    dt, t_max = float(settings["dt"]), float(settings["t_max"])
    k1, k0 = inputs["k1"], inputs["k0"]  # the printed 5 and 140 of Eq. (1)
    p = k1 - b
    disc = p * p - 4 * 0.04 * k0
    v = (-p - math.sqrt(disc)) / (2 * 0.04) if disc >= 0 else c
    u = b * v
    spikes = []
    n = int(round(t_max / dt))
    for k in range(n):
        if v >= vpeak:
            spikes.append(k * dt)
            v, u = c, u + d
        dv = 0.04 * v * v + k1 * v + k0 - u + current
        du = a * (b * v - u)
        v, u = v + dt * dv, u + dt * du
    if len(spikes) < 2:
        return {"rate_final": 0.0, "rate_first": 0.0}
    return {"rate_final": 1000.0 / (spikes[-1] - spikes[-2]),
            "rate_first": 1000.0 / (spikes[1] - spikes[0])}
