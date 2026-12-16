# The qualitative response of the five-branch (or, with gA = 0, four-branch) membrane to a constant
# current: "subthreshold response", "one spike" or "repetitive firing", the outcomes the paper prints
# for Fig. 7 (7.4 uA/cm^2 "fired one spike", 7.5 "fired an infinite train") and p. 93 (8.16 "gave a
# subthreshold response", 8.18 the lower bound for repetitive firing).
# The membrane of five_branch is integrated from rest by Heun at dt over t_window ms. Spikes are
# spikes.spike_times (0 mV, re-armed below -10 mV). The rule (the reader's; the paper states none):
#   no spike -> "subthreshold response"; exactly one -> "one spike";
#   at least three, the last beginning within two of its interspike intervals of the end of the window
#   (still firing when the window ends) -> "repetitive firing";
#   otherwise (a few spikes that stop) -> None.
# Units: mV, ms, uF/cm^2, mmho/cm^2, uA/cm^2.
import importlib.util
from pathlib import Path

from spikes import interspike_intervals


def _load(name):
    spec = importlib.util.spec_from_file_location(f"connor1977_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_fb = _load("five_branch")


def label(times, t_window):
    if not times:
        return "subthreshold response"
    if len(times) == 1:
        return "one spike"
    isi = interspike_intervals(times)
    if len(times) >= 3 and times[-1] >= t_window - 2 * isi[-1]:
        return "repetitive firing"
    return None


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS}
    t_window = settings["t_window"]
    times, _ = _fb.simulate(p, inputs["I"], settings.get("dt", 0.025), t_window)
    return {"outcome": label(times, t_window)}
