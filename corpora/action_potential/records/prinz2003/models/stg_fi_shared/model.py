# Steady-state firing rate of an STG model neuron under a DC current step, with the corpus's shared
# spike definition in place of the paper's count of voltage maxima (beside stg_fi, which counts maxima
# as the paper does). Same simulation as stg_fi: spontaneous steady state, step to I, new steady state
# by the stg_neuron approach rule, then a window of t_measure recorded at every step.
# Rate = spikes.firing_rate(spikes.spike_times(t, V, threshold, hysteresis), window): spikes per second,
# a spike being an upward crossing of `threshold` (shared default 0 mV, which is also the paper's
# "spikes (maxima > 0 mV)") with V falling `hysteresis` (default 10 mV) below it between spikes.
import importlib.util
import os

from spikes import firing_rate, spike_times

_here = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("_stg_prc_core", os.path.join(_here, "..", "stg_prc", "model.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)


def run(inputs, settings):
    dt = float(settings.get("dt", 0.05))
    t_meas = float(settings.get("t_measure", 10000.0))
    I = float(inputs["I"])
    q, s, t = P.approach(inputs, settings)
    if I != 0.0:
        q, s, t = P.approach(inputs, settings, Iinj=I, s=s)
    rec = []
    n = int(round(t_meas / dt))
    P.integrate(s, q, dt, n, t0=t, Iinj=I, record=rec)
    tt = [t + i * dt for i in range(len(rec))]
    vv = [r[0] for r in rec]
    st = spike_times(tt, vv, threshold=float(settings.get("threshold", 0.0)),
                     hysteresis=float(settings.get("hysteresis", 10.0)))
    return {"freq": 1000.0 * firing_rate(st, tt[0], tt[0] + t_meas)}
