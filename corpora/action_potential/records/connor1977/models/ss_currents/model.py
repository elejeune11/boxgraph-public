# Steady-state value of each ionic current and of their sum vs. membrane voltage (Fig. 8, p. 92).
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("connor1977_five_branch", Path(__file__).parent.parent / "five_branch" / "model.py")
_fb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_fb)


def run(inputs, settings):
    p = {k: inputs[k] for k in _fb.PARAMS if k != "C"}
    p["C"] = 1.0
    c = _fb.currents_ss(inputs["V"], p)
    return {"I_total": c["I_total"], "I_A": c["I_A"], "I_K": c["I_K"], "I_Na": c["I_Na"], "I_L": c["I_L"]}
