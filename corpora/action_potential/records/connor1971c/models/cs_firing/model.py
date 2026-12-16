# Whether eqns. (9) fire repetitively under one step of current: cs_membrane's code, run from
# rest as in cs_membrane, stopping after n_spikes spikes or t_max. Spikes and the rate come from
# the corpus's shared code with its defaults (spike_times: 0 mV, 10 mV hysteresis; steady_rate:
# skip=1). The label is "repetitive" when steady_rate gives a rate (at least three spikes within
# t_max), "one or two spikes" with fewer, "no spike" with none.

import importlib.util
from pathlib import Path

from spikes import spike_times, steady_rate

_spec = importlib.util.spec_from_file_location("connor1971c_cs_membrane_f",
                                               Path(__file__).parent.parent / "cs_membrane" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def run(inputs, settings):
    s = _cs.simulate(inputs, settings, inputs["I"], settings["t_max"], n_spikes=settings["n_spikes"], record=True)
    t, v = s["trace"]
    times = spike_times(t, v) if len(t) >= 3 else []
    if steady_rate(times) is not None:
        return {"firing": "repetitive"}
    return {"firing": "one or two spikes" if times else "no spike"}
