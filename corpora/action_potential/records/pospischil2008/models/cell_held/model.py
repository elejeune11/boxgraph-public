# Steady potential of the LTS cell of Fig. 9 under a DC current: the most hyperpolarized stable zero
# of the steady-state membrane current (gate functions from cell_pulse, as printed in Sect. 2.2).
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location(f"pospischil2008_{name}", Path(__file__).parent.parent / name / "model.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_cell = _load("cell_pulse")

PARAMS = ["gleak", "Eleak", "gNa", "ENa", "gKd", "EK", "VT", "gM", "gT", "ECa", "Vx"]


def run(inputs, settings):
    p = {k: float(inputs[k]) for k in PARAMS}
    A = _cell.area_cm2(float(inputs["L"]), float(inputs["d"]))
    i_density = float(inputs["I_dc"]) * 1e-3 / A  # nA -> uA/cm^2
    return {"V": _cell.held_potential(p, i_density)}
