# Stot = S_tau + kp Sp + km [Sm + kc Sc] - ks (p. 5), with the signals of p. 4-5.
# "log" read as log10, shear stress in dyn/cm2, pressure in mmHg, flow in nl/min (the units of Table 1).
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "pries2001_tau_e", Path(__file__).resolve().parent.parent / "tau_e_pressure" / "model.py")
_te = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_te)


def run(inputs, settings):
    s_tau = math.log10(inputs["tau_w"] + inputs["tau_ref"])
    s_p = -math.log10(_te.run({"P": inputs["P"]}, {})["tau_e"])
    s_m = math.log10(1.0 + inputs["Jm"] / (inputs["Q"] + inputs["Qref"]))
    s_c = inputs["Jc"] / (inputs["Jc"] + inputs["J0"])
    stot = s_tau + inputs["kp"] * s_p + inputs["km"] * (s_m + inputs["kc"] * s_c) - inputs["ks"]
    return {"Stot": stot}
