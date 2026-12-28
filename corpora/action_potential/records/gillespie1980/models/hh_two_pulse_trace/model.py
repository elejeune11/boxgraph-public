# The current whose peak hh_two_pulse finds, at time t from the start of the test pulse (outward positive).
# The rates are those of hh_two_pulse; each segment of the programme is solved exactly.
import importlib.util
import math
import os

_p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hh_two_pulse", "model.py")
_s = importlib.util.spec_from_file_location("gillespie_hh_two_pulse", _p)
_base = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_base)


def run(inputs, settings):
    p = inputs
    x = (p["T"] - p["T_ref"]) / 10
    phi_m, phi_h = p["q10_m"] ** x, p["q10_h"] ** x / p["divisor"]
    m, _, h, _ = _base._gates(p["E_hold"] - p["E0"], phi_m, phi_h)
    for V, t in ((p["V_cond"], p["dt_cond"]), (p["E_hold"], p["gap"]), (p["V_test"], p["t"])):
        mi, tm, hi, th = _base._gates(V - p["E0"], phi_m, phi_h)
        m, h = mi + (m - mi) * math.exp(-t / tm), hi + (h - hi) * math.exp(-t / th)
    return {"I": p["gbar_Na"] * m ** 3 * h * (p["V_test"] - p["V_Na"])}  # mS/cm2 * mV = uA/cm2
