# Hodgkin's class of excitability of one neuron of Eqs. (1)-(3), with the quadratic of Eq. (1) written
# 0.04 v^2 + k1 v + k0, from its own simulated f-I sweep. For each current in the setting `currents`
# the neuron starts at the stable rest of I = 0 (u = b v; at v = c if there is none) and is stepped to
# that current for t_max ms (forward Euler, step dt); spikes are drawn up to v_peak before the reset
# (Fig. 3 caption). Spike times come from the corpus's shared code (spike_times: upward crossing of
# 0 mV) and the class from excitability.excitability_sweep (Hodgkin's definitions, its defaults), which finds
# the onset of sustained firing by bisection between the currents of the setting. The label is returned
# as the paper prints it ("Class 1"), or None where the rule cannot decide. Also returned: the rate at
# the onset and the top rate the class was judged against, in Hz.
import math

from excitability import excitability_sweep
from spikes import spike_times


def simulate(a, b, c, d, current, vpeak, k1, k0, dt, t_max):
    p = k1 - b
    disc = p * p - 4 * 0.04 * k0
    v = (-p - math.sqrt(disc)) / (2 * 0.04) if disc >= 0 else c
    u = b * v
    ts, vs = [0.0], [v]
    for k in range(int(round(t_max / dt))):
        dv = 0.04 * v * v + k1 * v + k0 - u + current
        du = a * (b * v - u)
        v, u = v + dt * dv, u + dt * du
        if not math.isfinite(v):
            return None
        if v >= vpeak:
            ts.append((k + 1) * dt)
            vs.append(vpeak)
            ts.append((k + 1) * dt + dt * 1e-3)
            v, u = c, u + d
            vs.append(v)
        else:
            ts.append((k + 1) * dt)
            vs.append(v)
    return ts, vs


def run(inputs, settings):
    dt, t_max = float(settings["dt"]), float(settings["t_max"])

    def fire(current):
        out = simulate(inputs["a"], inputs["b"], inputs["c"], inputs["d"], current, inputs["v_peak"],
                       inputs["k1"], inputs["k0"], dt, t_max)
        if out is None:
            raise OverflowError
        return spike_times(*out)

    try:
        o = excitability_sweep(fire, settings["currents"], t_max)
    except OverflowError:
        return {"excitability": None, "onset_rate": None, "max_rate": None}
    return {"excitability": None if o["class"] is None else o["class"].capitalize(),
            "onset_rate": None if o["onset_rate"] is None else 1000.0 * o["onset_rate"],
            "max_rate": None if o["top_rate"] is None else 1000.0 * o["top_rate"]}
