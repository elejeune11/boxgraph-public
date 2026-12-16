# Anode-break excitation (p. 535-536): eqn. (26) solved with I = 0 and the initial conditions that
# V = V_hold (+30 mV) and m, n and h have their steady state values for V = V_hold, when t = 0.
# The impulse is measured as in Table 4; Table 5 integrates from when V = 0 before the spike.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hh_core", Path(__file__).parent.parent / "hh_membrane" / "model.py")
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    p = dict(inputs)
    p["V0"] = p["V_cond"] = p.pop("V_hold")
    t, V, n, m, h, dVdt = hh.simulate(p, settings)
    return hh.features(p, t, V, n, m, h, dVdt, "zero")
