# Type of excitability (Type I, Type II or Type II*) of the Connor-Stevens model with ICa, from the model's
# own FI sweep, by the paper's stated criteria:
#  - Type I: the firing frequency smoothly approaches zero at current threshold (p. 1); Type II and
#    Type II*: a sharp jump to a nonzero minimum frequency at threshold (pp. 1, 4). This is Hodgkin's
#    class 1 / class 2 distinction, decided by the corpus's shared excitability.excitability_sweep (its defaults).
#  - Type II against Type II*: "the case where gs(Vth) is strictly negative (Type II) and strictly
#    positive (Type II*)" (p. 4), with gs(Vth) from cs_dic_slow at the input Vth.
# The sweep: cs_fi's simulation (start at V0 with gates at steady state, current held for t_max; spike
# times from the shared code) at currents i_lo, i_lo + i_step, ..., i_hi, between which excitability_sweep
# finds the lowest current with sustained firing by bisection (the paper extracts the minimum
# frequency with steps of 0.001 uA/cm2, p. 8).
# Returns None when the rule cannot decide (excitability.excitability_sweep lists the cases), for class 3, or
# when gs(Vth) = 0.
# Units: mV, ms, uA/cm^2, mS/cm^2.
import importlib.util
from pathlib import Path

from excitability import excitability_sweep
from spikes import spike_times

_spec = importlib.util.spec_from_file_location("drion2015_cs_fi_for_type", Path(__file__).parent.parent / "cs_fi" / "model.py")
_fi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fi)


def sweep(p, s):
    n = int(round((s["i_hi"] - s["i_lo"]) / s["i_step"]))
    currents = [s["i_lo"] + k * s["i_step"] for k in range(n + 1)]

    def fire(c):
        return spike_times(*_fi.trace(p, c, p["V0"], s["dt"], s["t_max"]), threshold=s["spike_threshold"])

    return excitability_sweep(fire, currents, s["t_max"])


def run(inputs, settings):
    cls = sweep(inputs, settings)["class"]
    if cls == "class 1":
        return {"type": "Type I"}
    if cls == "class 2":
        g = _fi._cs.gs(inputs["Vth"], inputs)
        if g < 0:
            return {"type": "Type II"}
        if g > 0:
            return {"type": "Type II*"}
    return {"type": None}
