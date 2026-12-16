# Time course of the anode-break response (p. 535-536, Fig. 22A): eqn. (26) with I = 0 and the
# initial conditions that V = V_hold (+30 mV) and m, n and h have their steady-state values for
# V = V_hold, when t = 0; read at time t. Uses hh_membrane_trace (and through it hh_membrane).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hh_trace", Path(__file__).parent.parent / "hh_membrane_trace" / "model.py")
tr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(tr)


def run(inputs, settings):
    p = dict(inputs)
    t = p.pop("t")
    p["V0"] = p["V_cond"] = p.pop("V_hold")
    return tr.at_time(p, settings, t)
