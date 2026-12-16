# Type of excitability (Type I, Type II or Type II*) of the 2D reduced Connor-Stevens model (Fig. 7), from
# the model's own FI sweep and its onset bifurcation, by the paper's stated criteria:
#  - Type I: the firing frequency smoothly approaches zero at current threshold (p. 1), decided as
#    Hodgkin's class 1 by the corpus's shared spikes.excitability_class (defaults low = 0.1, high = 0.3);
#  - otherwise (class 2, a jump at threshold): Type II when spiking starts at an Andronov-Hopf
#    bifurcation, Type II* when it starts at a saddle node (with a fold limit cycle at offset) (Fig. 7 and
#    p. 7). The onset bifurcation is reduced_cs_bifurcation's: a saddle node where dI_ss/dV = 0, a Hopf
#    point otherwise.
# The sweep: reduced_cs_fi's simulation (start at V0 with w = w_oo(V0); shared spike times and rate) at
# currents i_lo, i_lo + i_step, ..., i_hi, plus the current threshold located by bisection to i_tol
# between the last silent and the first repetitive grid current.
# Returns None when the rule cannot decide (no repetitive firing in the range, firing already at i_lo,
# excitability_class undecided or class 3).
# Units: mV, ms, uA/cm^2, mS/cm^2.
import importlib.util
from pathlib import Path

from spikes import excitability_class

_spec = importlib.util.spec_from_file_location("drion2015_reduced_fi_for_type", Path(__file__).parent.parent / "reduced_cs_fi" / "model.py")
_rfi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rfi)
_red = _rfi._red


def _at(p, s, c):
    q = dict(p)
    q["Iapp"] = c
    return _rfi.spikes_rate(q, s)


def sweep(p, s):
    n = int(round((s["i_hi"] - s["i_lo"]) / s["i_step"]))
    currents = [s["i_lo"] + k * s["i_step"] for k in range(n + 1)]
    counts, rates = [], []
    for c in currents:
        k, r = _at(p, s, c)
        counts.append(k)
        rates.append(r)
    rep = [i for i, r in enumerate(rates) if r is not None]
    if rep and rep[0] > 0:
        j = rep[0]
        lo, hi = currents[j - 1], currents[j]
        while hi - lo > s["i_tol"]:
            mid = 0.5 * (lo + hi)
            if _at(p, s, mid)[1] is not None:
                hi = mid
            else:
                lo = mid
        k, r = _at(p, s, hi)
        currents.insert(j, hi)
        counts.insert(j, k)
        rates.insert(j, r)
    return currents, counts, rates


def run(inputs, settings):
    p, s = inputs, settings
    currents, counts, rates = sweep(p, s)
    if rates[0] is not None:
        return {"type": None}
    cls = excitability_class(currents, counts, rates, low=s.get("low", 0.1), high=s.get("high", 0.3))
    if cls == "class 1":
        return {"type": "Type I"}
    if cls == "class 2":
        _, Vb = _red.onset(p, s["v_lo"], s["v_hi"], s["dv"])
        saddle_node = abs(_red._slope(Vb, p)) < 1e-6
        return {"type": "Type II*" if saddle_node else "Type II"}
    return {"type": None}
