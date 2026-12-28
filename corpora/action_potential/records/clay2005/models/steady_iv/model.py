# The steady-state current-voltage relation of the model of Fig. 15 (p. 80), as the sum of the currents the text gives:
# I_K (Eq. 4 with E_K constant), the sustained Vandenberg-Bezanilla I_Na (corrected equations), I_Cl (Eq. 9), I_NaP (Eq. 10)
# and the cation current g (V + 49) with g = 0.3 or 0 (p. 77). uA/cm^2, outward positive. V_turn: where the relation has its
# minimum above settings.lo, the most positive end of its negative-slope region (None if it has none).
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("clay2005_inap", Path(__file__).parent.parent / "inap_eq10" / "model.py")
E = importlib.util.module_from_spec(_s)
_s.loader.exec_module(E)

_s2 = importlib.util.spec_from_file_location("clay2005_vb", Path(__file__).parent.parent / "vb_peak_ina" / "model.py")
B = importlib.util.module_from_spec(_s2)
_s2.loader.exec_module(B)


def i_cl(V, p):
    v = V / p["kTq"]
    f = 1.0 if abs(v) < 1e-9 else v / (E.math.exp(v) - 1)
    return p["PCl"] * p["kTq"] * f * (E.math.exp(v) - p["rCl"])


def background(p):
    """I_Cl + I_NaP + the cation current."""
    return lambda V: i_cl(V, p) + E.value(V, p) + p["gcat"] * (V - p["EL"])


def total(V, p):
    k = B.M.KNx(p)
    m = B.M.Membrane(p, k, None, "ghk", False, background=background(p))
    na = B.NaVB(p, False)
    return m.i_k(V, k.open(k.steady(V)), 0.0) + na.current(V, na.steady(V)) + m.bg(V)


def run(inputs, settings):
    p = inputs
    n = int(round((settings["hi"] - settings["lo"]) / settings["step"]))
    h = settings["step"]
    vs = [settings["lo"] + h * i for i in range(n + 1)]
    I = [total(v, p) for v in vs]
    i = min(range(len(vs)), key=lambda j: I[j])
    zero = next((vs[j] + h * I[j] / (I[j] - I[j + 1]) for j in range(len(vs) - 1) if I[j] < 0 <= I[j + 1]), None)
    return {"I": total(p["V"], p), "V_turn": vs[i] if 0 < i < len(vs) - 1 else None, "V_zero": zero}
