# Hodgkin's (1948) class of excitability of eqns. (9), from the model's own f-I sweep.
# The membrane is cs_membrane's code, run once per current of the setting `currents` (nA; the
# abscissa of Fig. 8 runs from 0 to 8 nA), each from rest as in cs_membrane, stopping after
# n_spikes spikes or t_max. Spike times, rates and the class come from the corpus's shared code
# with its defaults: spike_times (0 mV, 10 mV hysteresis), steady_rate (skip=1, so the rate of
# repetitive firing needs at least three spikes within t_max), excitability_class (low = 0.1,
# high = 0.3), rheobase and fi_slope. Rates are in 1/s.

import importlib.util
from pathlib import Path

from spikes import excitability_class, fi_slope, rheobase, spike_times, steady_rate

_spec = importlib.util.spec_from_file_location("connor1971c_cs_membrane",
                                               Path(__file__).parent.parent / "cs_membrane" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def run(inputs, settings):
    currents = [float(c) for c in settings["currents"]]
    counts, rates = [], []
    for c in currents:
        s = _cs.simulate(inputs, settings, c, settings["t_max"], n_spikes=settings["n_spikes"], record=True)
        t, v = s["trace"]
        times = spike_times(t, v) if len(t) >= 3 else []
        r = steady_rate(times)
        counts.append(len(times))
        rates.append(1000.0 * r if r is not None else None)
    return {
        "excitability": excitability_class(currents, counts, rates),
        "onset_current": rheobase(currents, counts) if rheobase(currents, counts) is not None else float("nan"),
        "fI_slope": fi_slope(currents, rates) if fi_slope(currents, rates) is not None else float("nan"),
    }
