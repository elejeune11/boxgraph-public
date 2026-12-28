# Hodgkin's (1948) type of excitability of the Appendix A membrane (hh_membrane), from the model's own
# sweep of sustained current pulses, with the corpus's shared spike definitions (shared/spikes.py).
# At each current of settings["currents"] (uA/cm^2) the membrane of hh_membrane is integrated from rest
# for the pulse duration `dur` (hh_membrane.simulate, step dt). Spikes are spikes.spike_times (0 mV,
# re-armed below -10 mV, the defaults). The label is excitability.excitability_sweep's: repetitive firing is a
# train that lasts to the end of the pulse (at least four spikes), so one or two spikes, or a train that dies
# out, count as no repetitive firing (the paper's type 3: "fired at most once or twice, or not at all",
# p. 1); the onset is found by bisection between the currents of the sweep. It is returned in the paper's
# word ("type 1", "type 2", "type 3"), or None when the rule cannot decide.
# `stim_sign` = -1 is Eq. A1 as printed (the variant fi_type_stim_sign uses +1, as hh_membrane_stim_sign).
import importlib.util
from pathlib import Path

from excitability import excitability_sweep
from spikes import spike_times

_spec = importlib.util.spec_from_file_location("clay2008_hh_membrane_fi", Path(__file__).parent.parent / "hh_membrane" / "model.py")
_hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hh)

WORDS = {"class 1": "type 1", "class 2": "type 2", "class 3": "type 3"}


def evaluate(inputs, settings, stim_sign):
    p = {k: inputs[k] for k in _hh.PARAMS}
    dur, dt = inputs["dur"], settings["dt"]

    def fire(I):
        return spike_times(*_hh.simulate(p, I, dur, dt, stim_sign)[:2])

    return {"excitability": WORDS.get(excitability_sweep(fire, settings["currents"], dur)["class"])}


def run(inputs, settings):
    return evaluate(inputs, settings, stim_sign=-1.0)
