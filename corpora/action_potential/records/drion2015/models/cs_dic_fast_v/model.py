# Fast DIC gf(V) of the Connor-Stevens model with ICa (Fig. 3A Right, red), two timescales of ref. 18:
#   gf(V) = sum_X w_f,X(V) (dVdot/dX)(dX_oo/dV) * Cm,  w_f = 1 - w_s
# with w_s as in cs_dic_slow (0 for tau_X <= tau_f = tau_mNa, 1 for tau_X > tau_s = tau_mKd, linear in
# log tau_X between). As for gs, only the gating terms count: the instantaneous (ohmic) conductances
# g x (V - E) and the leak are not part of the fast DIC in this reading of ref. 18 (see questions).
# Units: mV, ms, mS/cm^2.
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("drion2015_cs_dic_slow_for_gf", Path(__file__).parent.parent / "cs_dic_slow" / "model.py")
_cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cs)


def gf(V, p):
    g = _cs.hh(V, p)
    a = _cs.ia(V)
    tf, ts = g["tau_m"], g["tau_n"]

    def wf(tau):
        return 1.0 - _cs._w_slow(tau, tf, ts)

    def m3(v):
        return _cs.hh(v, p)["m_inf"] ** 3

    def hinf(v):
        return _cs.hh(v, p)["h_inf"]

    def n4(v):
        return _cs.hh(v, p)["n_inf"] ** 4

    def a3(v):
        return _cs.ia(v)["A3_inf"]

    def binf(v):
        return _cs.ia(v)["B_inf"]

    def m2ca(v):
        return _cs.mca_inf(v) ** 2

    d = _cs._d
    na = -(wf(g["tau_m"]) * d(m3, V) * g["h_inf"] + wf(g["tau_h"]) * g["m_inf"] ** 3 * d(hinf, V)) * (V - p["VNa"])
    kd = -(wf(g["tau_n"]) * d(n4, V)) * (V - p["VK"])
    ka = -(wf(a["tau_A"]) * d(a3, V) * a["B_inf"] + wf(a["tau_B"]) * a["A3_inf"] * d(binf, V)) * (V - p["VK"])
    ca = -(wf(p["tau_mCa"]) * d(m2ca, V)) * (V - p["VCa"])
    return p["gNa"] * na + p["gKd"] * kd + p["gA"] * ka + p["gCa"] * ca


def run(inputs, settings):
    return {"gf": gf(inputs["V"], inputs)}
