# Whether the 'membrane' of Hodgkin & Huxley (1952d) answers a short shock with an action potential or
# only a subthreshold response (p. 525, Fig. 12; p. 535, "a definite threshold"). Eqn. (26) with I = 0 is
# integrated as in hh_membrane (whose rate functions and integrator are loaded): V(0) = -dep0 with n, m, h
# at their resting values (p. 522).
#
# Spikes are counted with the corpus's shared definition (spikes.spike_peaks). The paper's V is the
# displacement from rest with depolarization negative, so the trace is passed with polarity -1, and the
# shared default level (0, meant for an absolute potential) is replaced by a depolarization of `threshold`
# mV from rest (settings). The resting state before the instantaneous shock (V = 0 at t < 0) is put in
# front of the trace, so that a shock which itself carries V beyond the level (the 90 mV run) counts as
# an upward crossing, as it is one. At least one spike -> "action potential", none -> "subthreshold
# response".
import importlib.util
from pathlib import Path

from spikes import spike_peaks

_spec = importlib.util.spec_from_file_location("hh_core", Path(__file__).parent.parent / "hh_membrane" / "model.py")
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    p = dict(inputs)
    p["V0"] = -p.pop("dep0")
    p["V_cond"] = 0.0
    t, V, n, m, h, _ = hh.simulate(p, settings)
    t, V = list(t), list(V)
    if settings.get("pre_shock_rest", True):
        t = [t[0] - float(settings.get("dt", 0.01))] + t
        V = [0.0] + V
    peaks = spike_peaks(t, V, threshold=float(settings["threshold"]),
                        hysteresis=float(settings.get("hysteresis", 10.0)), polarity=int(settings["polarity"]))
    return {"response": "action potential" if peaks else "subthreshold response"}
