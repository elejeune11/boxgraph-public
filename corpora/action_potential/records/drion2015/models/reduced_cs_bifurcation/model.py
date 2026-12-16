# Onset bifurcation of the 2D reduced Connor-Stevens model (Methods, p. 8; Fig. 7).
# Fast variables instantaneous: m_Na = m_Na,oo(V), m_A = m_A,oo(V). One slow variable w:
#   m_Kd = w, h_Na = h_Na,oo(w_oo^-1(w)), h_A = h_A,oo(w_oo^-1(w)),
# with w_oo(V) = m_Kd,oo(V) = 1/(1.05 + exp(-0.065 (41.6 + V)))  (the printed exponential fit) and
# its printed inverse m_Kd,oo^-1(V) = -(200 log(1/V - 21/20))/13 - 208/5 (log = natural log).
#   Cm dV/dt = Iapp - gNa m^3 h (V - VNa) - gKd w^4 (V - VK) - gA mA^3 hA (V - VK) - gleak (V - Vleak)
#   dw/dt = (w_oo(V) - w) / tau_w(V),  tau_w(V) = tau_w_factor * tau_mKd(V)   [tau_w is not printed]
# Equilibria: Iapp = I_ss(V) = I_ion(V, w_oo(V)). Scanning the lowest (resting) branch upward in V,
# the onset of spiking is the first of: an Andronov-Hopf point (trace of the Jacobian crosses zero
# from below with positive determinant) or a saddle node (dI_ss/dV = 0, a local maximum of I_ss).
# Output: the applied current at that point (uA/cm^2), and the potential there (mV).
# The full-model gating functions (ref. 3) come from cs_dic_slow.
import importlib.util
import math
from pathlib import Path

from scipy.optimize import brentq

_spec = importlib.util.spec_from_file_location("drion2015_cs_dic_slow", Path(__file__).parent.parent / "cs_dic_slow" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def w_inf(V):
    return 1 / (1.05 + math.exp(-0.065 * (41.6 + V)))


def w_inv(w):
    return -(200 * math.log(1 / w - 21 / 20)) / 13 - 208 / 5


def i_ion(V, w, p):
    g = _cs.hh(V, p)
    a = _cs.ia(V)
    Vw = w_inv(w)
    h = _cs.hh(Vw, p)["h_inf"]
    hA = _cs.ia(Vw)["B_inf"]
    return (p["gNa"] * g["m_inf"] ** 3 * h * (V - p["VNa"]) + p["gKd"] * w ** 4 * (V - p["VK"])
            + p["gA"] * a["A3_inf"] * hA * (V - p["VK"]) + p["gleak"] * (V - p["Vleak"]))


def i_ss(V, p):
    return i_ion(V, w_inf(V), p)


def _jac(V, p, eps=1e-5):
    w = w_inf(V)
    C = p["Cm"]
    tw = p["tau_w_factor"] * _cs.hh(V, p)["tau_n"]
    j11 = -(i_ion(V + eps, w, p) - i_ion(V - eps, w, p)) / (2 * eps) / C
    j12 = -(i_ion(V, w + eps * 1e-3, p) - i_ion(V, w - eps * 1e-3, p)) / (2 * eps * 1e-3) / C
    j21 = (w_inf(V + eps) - w_inf(V - eps)) / (2 * eps) / tw
    j22 = -1 / tw
    return j11 + j22, j11 * j22 - j12 * j21


def _slope(V, p, eps=1e-5):
    return (i_ss(V + eps, p) - i_ss(V - eps, p)) / (2 * eps)


def onset(p, v_lo, v_hi, dv):
    n = int(round((v_hi - v_lo) / dv))
    V0 = v_lo
    tr0, _ = _jac(V0, p)
    s0 = _slope(V0, p)
    for k in range(1, n + 1):
        V1 = v_lo + k * dv
        tr1, det1 = _jac(V1, p)
        s1 = _slope(V1, p)
        if s0 > 0 >= s1:  # local maximum of I_ss: saddle node
            Vb = brentq(lambda v: _slope(v, p), V0, V1, xtol=1e-12)
            return i_ss(Vb, p), Vb
        if tr0 < 0 <= tr1 and det1 > 0:  # Andronov-Hopf
            Vb = brentq(lambda v: _jac(v, p)[0], V0, V1, xtol=1e-12)
            return i_ss(Vb, p), Vb
        V0, tr0, s0 = V1, tr1, s1
    raise ValueError("no onset bifurcation in the scanned range")


def run(inputs, settings):
    I, V = onset(inputs, settings.get("v_lo", -90.0), settings.get("v_hi", -30.0), settings.get("dv", 0.01))
    return {"I_onset": I, "V_onset": V}
