# Whether the interspike intervals of eqns. (9) stay the same along a train under one step of
# current: cs_membrane's code, run from rest as in cs_membrane, stopping after n_spikes spikes or
# t_max. Spike times and intervals come from the corpus's shared code with its defaults
# (spike_times: 0 mV, 10 mV hysteresis; interspike_intervals).
#
# The label compares every later interval with the first one (the paper: "the first and each
# succeeding interval are all of the same length", p. 51):
#   "constant"     every later interval within `tolerance` (a fraction) of the first;
#   "lengthening"  every later interval longer than the first by more than `tolerance`;
#   "shortening"   every later interval shorter than the first by more than `tolerance`;
#   None           fewer than n_spikes spikes within t_max, or later intervals on both sides.
# interval_ratio is the last interval over the first (nan with fewer than three spikes).

import importlib.util
from pathlib import Path

from spikes import interspike_intervals, spike_times

_spec = importlib.util.spec_from_file_location("connor1971c_cs_membrane_i",
                                               Path(__file__).parent.parent / "cs_membrane" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def run(inputs, settings):
    n = int(settings["n_spikes"])
    tol = float(settings["tolerance"])
    s = _cs.simulate(inputs, settings, inputs["I"], settings["t_max"], n_spikes=n, record=True)
    t, v = s["trace"]
    times = spike_times(t, v) if len(t) >= 3 else []
    isi = interspike_intervals(times)
    if len(isi) < 2:
        return {"pattern": None, "interval_ratio": float("nan")}
    ratios = [x / isi[0] for x in isi[1:]]
    label = None
    if len(times) >= n:
        if all(abs(r - 1.0) <= tol for r in ratios):
            label = "constant"
        elif all(r > 1.0 + tol for r in ratios):
            label = "lengthening"
        elif all(r < 1.0 - tol for r in ratios):
            label = "shortening"
    return {"pattern": label, "interval_ratio": ratios[-1]}
