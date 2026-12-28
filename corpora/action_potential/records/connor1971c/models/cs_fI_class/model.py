# Hodgkin's (1948) class of excitability of eqns. (9), from the model's own f-I sweep.
# The membrane is cs_membrane's code, run once per current of the setting `currents` (nA; the
# abscissa of Fig. 8 runs from 0 to 8 nA), each from rest as in cs_membrane, stopping after
# n_spikes spikes or t_max. Spike times and the class come from the corpus's shared code with its
# defaults: spike_times (0 mV, 10 mV hysteresis) and excitability_sweep, which finds the onset of
# sustained firing by bisection between the currents of the setting. onset_current (rheobase) and
# fI_slope (fi_slope) are of the sweep itself, the rate at each current being steady_rate of the first
# three spikes (one interval after the first). Rates are in 1/s.

import importlib.util
from pathlib import Path

from excitability import excitability_sweep
from spikes import fi_slope, rheobase, spike_times, steady_rate

_spec = importlib.util.spec_from_file_location("connor1971c_cs_membrane",
                                               Path(__file__).parent.parent / "cs_membrane" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def run(inputs, settings):
    currents = [float(c) for c in settings["currents"]]
    t_max, n = settings["t_max"], settings["n_spikes"]
    done = {}

    def fire(c):
        if c not in done:
            t, v = _cs.simulate(inputs, settings, c, t_max, n_spikes=n, record=True)["trace"]
            times = spike_times(t, v) if len(t) >= 3 else []
            done[c] = (times, min(t[-1], t_max) if len(t) else t_max)
        return done[c]

    counts, rates = [], []
    for c in currents:
        times = fire(c)[0]
        r = steady_rate(times[:3])
        counts.append(len(times))
        rates.append(1000.0 * r if r is not None else None)
    rheo, slope = rheobase(currents, counts), fi_slope(currents, rates)
    return {
        "excitability": excitability_sweep(fire, currents, t_max)["class"],
        "onset_current": rheo if rheo is not None else float("nan"),
        "fI_slope": slope if slope is not None else float("nan"),
    }
