# Hodgkin's (1948) type of excitability of the Appendix A membrane (hh_membrane), from the model's own
# sweep of sustained current pulses, with the corpus's shared spike definitions (shared/spikes.py).
# At each current of settings["currents"] (uA/cm^2) the membrane of hh_membrane is integrated from rest
# for the pulse duration `dur` (hh_membrane.simulate, step dt). Spikes are spikes.spike_times (0 mV,
# re-armed below -10 mV, the defaults); the rate of repetitive firing is spikes.steady_rate (default
# skip = 1: the mean interval after the first), None with fewer than three spikes, so one or two spikes
# count as no repetitive firing (the paper's type 3: "fired at most once or twice, or not at all", p. 1).
# The label is spikes.excitability_class on the sweep (defaults low = 0.1, high = 0.3), returned in the
# paper's word ("type 1", "type 2", "type 3"), or None when the rule cannot decide (no spike at all, or
# an onset rate between the two fractions).
# `stim_sign` = -1 is Eq. A1 as printed (the variant fi_type_stim_sign uses +1, as hh_membrane_stim_sign).
import importlib.util
from pathlib import Path

from spikes import excitability_class, spike_times, steady_rate

_spec = importlib.util.spec_from_file_location("clay2008_hh_membrane_fi", Path(__file__).parent.parent / "hh_membrane" / "model.py")
_hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hh)

WORDS = {"class 1": "type 1", "class 2": "type 2", "class 3": "type 3"}


def sweep(p, currents, dur, dt, stim_sign):
    counts, rates = [], []
    for I in currents:
        ts, vs = _hh.simulate(p, I, dur, dt, stim_sign)
        times = spike_times(ts, vs)
        counts.append(len(times))
        r = steady_rate(times)
        rates.append(1000.0 * r if r is not None else None)  # 1/ms -> 1/s
    return counts, rates


def evaluate(inputs, settings, stim_sign):
    p = {k: inputs[k] for k in _hh.PARAMS}
    currents = sorted(float(c) for c in settings["currents"])
    counts, rates = sweep(p, currents, inputs["dur"], settings["dt"], stim_sign)
    cls = excitability_class(currents, counts, rates)
    return {"excitability": WORDS.get(cls) if cls is not None else None}


def run(inputs, settings):
    return evaluate(inputs, settings, stim_sign=-1.0)
