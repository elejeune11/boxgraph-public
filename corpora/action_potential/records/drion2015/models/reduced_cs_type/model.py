# Type of excitability (Type I, Type II or Type II*) of the 2D reduced Connor-Stevens model (Fig. 7), from
# the model's own FI sweep and its onset bifurcation, by the paper's stated criteria:
#  - Type I: the firing frequency smoothly approaches zero at current threshold (p. 1), decided as
#    Hodgkin's class 1 by the corpus's shared excitability.excitability_sweep (its defaults);
#  - otherwise (class 2, a jump at threshold): Type II when spiking starts at an Andronov-Hopf
#    bifurcation, Type II* when it starts at a saddle node (with a fold limit cycle at offset) (Fig. 7 and
#    p. 7). The onset bifurcation is reduced_cs_bifurcation's: a saddle node where dI_ss/dV = 0, a Hopf
#    point otherwise.
# The sweep: reduced_cs_fi's simulation (start at V0 with w = w_oo(V0), current held for t_max; shared
# spike times) at currents i_lo, i_lo + i_step, ..., i_hi, between which excitability_sweep finds the
# lowest current with sustained firing by bisection.
# Returns None when the rule cannot decide (excitability.excitability_sweep lists the cases) or for class 3.
# Units: mV, ms, uA/cm^2, mS/cm^2.
import importlib.util
from pathlib import Path

from excitability import excitability_sweep

_spec = importlib.util.spec_from_file_location("drion2015_reduced_fi_for_type", Path(__file__).parent.parent / "reduced_cs_fi" / "model.py")
_rfi = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_rfi)
_red = _rfi._red


def sweep(p, s):
    n = int(round((s["i_hi"] - s["i_lo"]) / s["i_step"]))
    currents = [s["i_lo"] + k * s["i_step"] for k in range(n + 1)]
    return excitability_sweep(lambda c: _rfi.times_of({**p, "Iapp": c}, s), currents, s["t_max"])


def run(inputs, settings):
    p, s = inputs, settings
    cls = sweep(p, s)["class"]
    if cls == "class 1":
        return {"type": "Type I"}
    if cls == "class 2":
        _, Vb = _red.onset(p, s["v_lo"], s["v_hi"], s["dv"])
        saddle_node = abs(_red._slope(Vb, p)) < 1e-6
        return {"type": "Type II*" if saddle_node else "Type II"}
    return {"type": None}
