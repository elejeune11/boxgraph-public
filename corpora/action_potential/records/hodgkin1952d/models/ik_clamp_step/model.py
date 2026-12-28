# Potassium current at time t after the potential is stepped from V0 (n steady) to V and held there:
# n^4 of n4_step (eqns. 6, 8-10, 12, 13, at 6.3 degC) in eqn. (4). V, V0, VK in mV are displacements
# from rest, depolarization negative; I_K is inward positive (p. 505).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "hodgkin1952d_n4_step", Path(__file__).parent.parent / "n4_step" / "model.py")
_n4 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_n4)


def run(inputs, settings):
    p = inputs
    n4 = _n4.run({"V": p["V"], "V0": p["V0"], "t": p["t"]}, {})["n4"]
    return {"IK": p["gK"] * n4 * (p["V"] - p["VK"])}  # mS/cm2 * mV = uA/cm2
