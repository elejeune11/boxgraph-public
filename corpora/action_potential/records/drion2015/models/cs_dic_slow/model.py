# Slow dynamic input conductance gs(V) of the Connor-Stevens model with an added L-type-like calcium
# current (Methods, p. 8), computed with two timescales (fast, slow) as in ref. 18:
#   gs(V) = sum_X w_s,X(V) (dVdot/dX)(dX_oo/dV) * Cm      (Eq. 1 generalised; C dV/dt = -I_ion)
# tau_f(V) = tau_mNa(V), tau_s(V) = tau_mKd(V) (p. 8). Weight of the slow timescale for a gating
# variable X with time constant tau_X (ref. 18): 0 if tau_X <= tau_f; (ln tau_X - ln tau_f) /
# (ln tau_s - ln tau_f) if tau_f < tau_X <= tau_s; 1 if tau_X > tau_s (only two timescales).
# Units: mV, ms, mS/cm^2 (= 1/ms for Cm = 1 uF/cm^2), uA/cm^2.
# The gating functions of the Connor-Stevens model are those of ref. 3 (Appendix); the paper here
# only says "Model equations are described in ref. 3". They are also used by reduced_cs_bifurcation.
import math


def _vtrap(x, k):
    if abs(x) < 1e-9:
        return k
    return x / math.expm1(x / k)


def hh(V, p):
    MSHFT, HSHFT, NSHFT = p["MSHFT"], p["HSHFT"], p["NSHFT"]
    phi, tn = p["phi"], p["tn_factor"]
    am = 0.1 * _vtrap(-(V + 35 + MSHFT), 10)
    bm = 4 * math.exp(-(V + 60 + MSHFT) / 18)
    ah = 0.07 * math.exp(-(V + 60 + HSHFT) / 20)
    bh = 1 / (math.exp(-(V + 30 + HSHFT) / 10) + 1)
    an = 0.01 * _vtrap(-(V + 50 + NSHFT), 10)
    bn = 0.125 * math.exp(-(V + 60 + NSHFT) / 80)
    return {
        "m_inf": am / (am + bm), "tau_m": (1 / phi) / (am + bm),
        "h_inf": ah / (ah + bh), "tau_h": (1 / phi) / (ah + bh),
        "n_inf": an / (an + bn), "tau_n": (tn / phi) / (an + bn),
    }


def ia(V):
    A3 = 0.0761 * math.exp((V + 94.22) / 31.84) / (1 + math.exp((V + 1.17) / 28.93))
    tA = 0.3632 + 1.158 / (1 + math.exp((V + 55.96) / 20.12))
    B = 1 / (1 + math.exp((V + 53.3) / 14.54)) ** 4
    tB = 1.24 + 2.678 / (1 + math.exp((V + 50) / 16.027))
    return {"A3_inf": A3, "A_inf": A3 ** (1 / 3), "B_inf": B, "tau_A": tA, "tau_B": tB}


def mca_inf(V):
    # printed: m_Ca,oo(V) = 1 / (1 + exp(-0.15 (V + 50)))
    return 1 / (1 + math.exp(-0.15 * (V + 50)))


def _w_slow(tau, tf, ts):
    if tau <= tf:
        return 0.0
    if tau > ts:
        return 1.0
    return (math.log(tau) - math.log(tf)) / (math.log(ts) - math.log(tf))


def _d(f, V, h=1e-4):
    return (f(V + h) - f(V - h)) / (2 * h)


def gs_terms(V, p):
    """Slow DIC contribution of each current, per unit of its maximal conductance (mS/cm^2 per mS/cm^2),
    and the gating time constants. Sign: dVdot/dX = -(dI/dX)/Cm, times Cm."""
    g = hh(V, p)
    a = ia(V)
    tf, ts = g["tau_m"], g["tau_n"]
    VNa, VK, VCa = p["VNa"], p["VK"], p["VCa"]
    m3 = lambda v: hh(v, p)["m_inf"] ** 3  # noqa: E731
    hinf = lambda v: hh(v, p)["h_inf"]  # noqa: E731
    n4 = lambda v: hh(v, p)["n_inf"] ** 4  # noqa: E731
    A3 = lambda v: ia(v)["A3_inf"]  # noqa: E731
    Bi = lambda v: ia(v)["B_inf"]  # noqa: E731
    m2ca = lambda v: mca_inf(v) ** 2  # noqa: E731
    # sodium: m (tau_m = tau_f, weight 0 on slow) and h
    na = -(_w_slow(g["tau_m"], tf, ts) * _d(m3, V) * g["h_inf"]
           + _w_slow(g["tau_h"], tf, ts) * g["m_inf"] ** 3 * _d(hinf, V)) * (V - VNa)
    kd = -(_w_slow(g["tau_n"], tf, ts) * _d(n4, V)) * (V - VK)
    ka = -(_w_slow(a["tau_A"], tf, ts) * _d(A3, V) * a["B_inf"]
           + _w_slow(a["tau_B"], tf, ts) * a["A3_inf"] * _d(Bi, V)) * (V - VK)
    ca = -(_w_slow(p["tau_mCa"], tf, ts) * _d(m2ca, V)) * (V - VCa)
    return {"Na": na, "Kd": kd, "A": ka, "Ca": ca}


def gs(V, p):
    t = gs_terms(V, p)
    return p["gNa"] * t["Na"] + p["gKd"] * t["Kd"] + p["gA"] * t["A"] + p["gCa"] * t["Ca"]


def run(inputs, settings):
    t = gs_terms(inputs["V"], inputs)
    return {
        "gs": gs(inputs["V"], inputs),
        "dgs_dgA": t["A"],
        "dgs_dgCa": t["Ca"],
        "sens_ratio": t["Ca"] / t["A"],
    }
