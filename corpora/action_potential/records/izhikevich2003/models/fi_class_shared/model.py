# Hodgkin's class of excitability of one neuron of Eqs. (1)-(3), with the quadratic of Eq. (1) written
# 0.04 v^2 + k1 v + k0, from its own simulated f-I sweep. For each current in the setting `currents`
# the neuron starts at the stable rest of I = 0 (u = b v; at v = c if there is none) and is stepped to
# that current for t_max ms (forward Euler, step dt); spikes are drawn up to v_peak before the reset
# (Fig. 3 caption). Spike times and the rate of repetitive firing come from the corpus's shared code
# with its defaults (spike_times: upward crossing of 0 mV; steady_rate: skip=1, so at least three
# spikes), and the class from spikes.excitability_class (Hodgkin's definitions, default low/high
# fractions). The label is returned as the paper prints it ("Class 1"), or None where the rule cannot
# decide. Also returned: the onset rate and the highest rate of the sweep, in Hz.
import math

from spikes import excitability_class, spike_times, steady_rate


def simulate(a, b, c, d, current, vpeak, k1, k0, dt, t_max):
    p = k1 - b
    disc = p * p - 4 * 0.04 * k0
    v = (-p - math.sqrt(disc)) / 0.08 if disc >= 0 else c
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
    currents = sorted(float(x) for x in settings["currents"])
    counts, rates = [], []
    for current in currents:
        out = simulate(inputs["a"], inputs["b"], inputs["c"], inputs["d"], current, inputs["v_peak"],
                       inputs["k1"], inputs["k0"], dt, t_max)
        if out is None:
            return {"excitability": None, "onset_rate": None, "max_rate": None}
        times = spike_times(*out)
        counts.append(len(times))
        rates.append(steady_rate(times))
    label = excitability_class(currents, counts, rates)
    rep = [r for r in rates if r is not None and r > 0]
    return {"excitability": None if label is None else label.capitalize(),
            "onset_rate": 1000.0 * rep[0] if rep else None,
            "max_rate": 1000.0 * max(rep) if rep else None}
