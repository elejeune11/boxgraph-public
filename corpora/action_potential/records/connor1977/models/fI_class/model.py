# Hodgkin's (1948) class of excitability of the five-branch (or, with gA = 0, four-branch) membrane,
# computed from the model's own f-I sweep with the corpus's shared definitions (shared/spikes.py).
# At each current of settings["currents"] (uA/cm^2) the membrane of five_branch (tau_B multiplied by
# tB_factor, as in five_branch_trace) is integrated from rest by Heun at dt until n_spikes spikes have
# begun or t_max is reached. Spikes are spikes.spike_times (0 mV, re-armed below -10 mV); the rate of
# repetitive firing is spikes.steady_rate (default: the mean interval after the first) over those
# spikes, None with fewer than three. The label is spikes.excitability_class on the sweep (Hodgkin's
# definitions), returned in the paper's numerals ("class I", "class II", "class III"), or None when the
# rule cannot decide. Units: mV, ms, uF/cm^2, mmho/cm^2, uA/cm^2.
import importlib.util
from pathlib import Path

from spikes import excitability_class, steady_rate


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_fb = _load("five_branch")
_tr = _load("five_branch_trace")

NUMERALS = {"class 1": "class I", "class 2": "class II", "class 3": "class III"}


def sweep(p, tB, currents, dt, t_max, n_spikes):
    counts, rates = [], []
    for I in currents:
        times, _ = _fb.simulate(p, I, dt, t_max, n_stop=n_spikes,
                             derivs=lambda y, I=I: _tr._derivs(y, p, I, tB))
        counts.append(len(times))
        r = steady_rate(times)
        rates.append(1000.0 * r if r is not None else None)
    return counts, rates


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS}
    currents = sorted(float(c) for c in settings["currents"])
    counts, rates = sweep(p, inputs["tB_factor"], currents, settings.get("dt", 0.025),
                          settings.get("t_max", 4000.0), settings.get("n_spikes", 6))
    cls = excitability_class(currents, counts, rates)
    return {"cls": NUMERALS.get(cls) if cls is not None else None}
