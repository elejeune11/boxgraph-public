# Hodgkin's (1948) class of excitability of the five-branch (or, with gA = 0, four-branch) membrane,
# computed from the model's own f-I sweep with the corpus's shared definitions (shared/spikes.py).
# At each current of settings["currents"] (uA/cm^2) the membrane of five_branch (tau_B multiplied by
# tB_factor, as in five_branch_trace) is integrated from rest by Heun at dt until n_spikes spikes have
# begun or t_max is reached. Spikes are spikes.spike_times (0 mV, re-armed below -10 mV). The label is
# excitability.excitability_sweep's (Hodgkin's definitions; the onset of sustained firing is found by bisection
# between the currents of the setting), returned in the paper's numerals ("class I", "class II",
# "class III"), or None when the rule cannot decide. Units: mV, ms, uF/cm^2, mmho/cm^2, uA/cm^2.
import importlib.util
from pathlib import Path

from excitability import excitability_sweep


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_fb = _load("five_branch")
_tr = _load("five_branch_trace")

NUMERALS = {"class 1": "class I", "class 2": "class II", "class 3": "class III"}


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS}
    dt, t_max, n = settings.get("dt", 0.025), settings.get("t_max", 4000.0), settings.get("n_spikes", 12)

    def fire(I):
        times, _ = _fb.simulate(p, I, dt, t_max, n_stop=n, derivs=lambda y: _tr._derivs(y, p, I, inputs["tB_factor"]))
        return times, times[-1] if len(times) >= n else t_max

    return {"cls": NUMERALS.get(excitability_sweep(fire, settings["currents"], t_max)["class"])}
