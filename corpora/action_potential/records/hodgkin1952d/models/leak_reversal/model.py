# Table 3, footnote (p. 520): V_l is the "exact value chosen to make the total ionic current zero at
# the resting potential (V = 0)". With eqn. (26) at V = 0 and n, m, h at their resting values from
# eqns. (9), (22), (25) and the rate constants of p. 519:
#   0 = gK n0^4 (0 - V_K) + gNa m0^3 h0 (0 - V_Na) + gl (0 - V_l).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("hh_core", Path(__file__).parent.parent / "hh_membrane" / "model.py")
hh = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hh)


def run(inputs, settings):
    n0, m0, h0 = (float(x) for x in hh.steady(0.0))
    IK = inputs["gK"] * n0 ** 4 * (0 - inputs["VK"])
    INa = inputs["gNa"] * m0 ** 3 * h0 * (0 - inputs["VNa"])
    return {"Vl": (IK + INa) / inputs["gl"]}
