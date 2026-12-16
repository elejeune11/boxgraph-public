# Type of excitability (Type I, Type II or Type II*) of the Connor-Stevens model with ICa, from the model's
# own FI sweep, by the paper's stated criteria:
#  - Type I: the firing frequency smoothly approaches zero at current threshold (p. 1); Type II and
#    Type II*: a sharp jump to a nonzero minimum frequency at threshold (pp. 1, 4). This is Hodgkin's
#    class 1 / class 2 distinction, decided by the corpus's shared spikes.excitability_class (defaults
#    low = 0.1, high = 0.3) on the sweep.
#  - Type II against Type II*: "the case where gs(Vth) is strictly negative (Type II) and strictly
#    positive (Type II*)" (p. 4), with gs(Vth) from cs_dic_slow at the input Vth.
# The sweep: the FI protocol of the Methods (cs_fi's simulation, start at V0 with gates at steady state,
# spike times and rates from the shared code as in cs_fi) at currents i_lo, i_lo + i_step, ..., i_hi,
# plus the current threshold located by bisection to i_tol between the last silent and the first
# repetitive grid current (the paper extracts the minimum frequency with steps of 0.001 uA/cm2, p. 8).
# Returns None when the rule cannot decide: no repetitive firing in the range, firing already at i_lo,
# excitability_class undecided, class 3, or gs(Vth) = 0.
# Units: mV, ms, uA/cm^2, mS/cm^2.
import importlib.util
from pathlib import Path

from spikes import excitability_class

_spec = importlib.util.spec_from_file_location("drion2015_cs_fi_for_type", Path(__file__).parent.parent / "cs_fi" / "model.py")
_fi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fi)


def sweep(p, s):
    n = int(round((s["i_hi"] - s["i_lo"]) / s["i_step"]))
    currents = [s["i_lo"] + k * s["i_step"] for k in range(n + 1)]
    counts, rates = [], []
    for c in currents:
        k, r = _fi.spikes_rate(p, c, s)
        counts.append(k)
        rates.append(r)
    rep = [i for i, r in enumerate(rates) if r is not None]
    if rep and rep[0] > 0:
        j = rep[0]
        i_th = _fi._bisect(lambda c: _fi.spikes_rate(p, c, s)[1] is not None, currents[j - 1], currents[j], s["i_tol"])
        k, r = _fi.spikes_rate(p, i_th, s)
        currents.insert(j, i_th)
        counts.insert(j, k)
        rates.insert(j, r)
    return currents, counts, rates


def run(inputs, settings):
    p, s = inputs, settings
    currents, counts, rates = sweep(p, s)
    if rates[0] is not None:
        return {"type": None}  # firing already at the lowest current: the threshold is not in the range
    cls = excitability_class(currents, counts, rates, low=s.get("low", 0.1), high=s.get("high", 0.3))
    if cls == "class 1":
        return {"type": "Type I"}
    if cls == "class 2":
        g = _fi._cs.gs(p["Vth"], p)
        if g < 0:
            return {"type": "Type II"}
        if g > 0:
            return {"type": "Type II*"}
    return {"type": None}
