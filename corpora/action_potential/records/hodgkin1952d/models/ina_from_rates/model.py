# Sodium current at time t after a step to V, the rate constants at V being given: eqns. (17) and (18) for m
# and h, (14) for g_Na, (3) for I_Na. V and VNa in mV are displacements from rest, depolarization negative;
# I_Na is inward positive (p. 505).
import math


def run(inputs, settings):
    p = inputs
    sm, sh = p["alpha_m"] + p["beta_m"], p["alpha_h"] + p["beta_h"]
    m_inf, h_inf = p["alpha_m"] / sm, p["alpha_h"] / sh
    m = m_inf - (m_inf - p["m0"]) * math.exp(-sm * p["t"])
    h = h_inf - (h_inf - p["h0"]) * math.exp(-sh * p["t"])
    return {"INa": p["gNa"] * m ** 3 * h * (p["V"] - p["VNa"])}  # mS/cm2 * mV = uA/cm2


def symbolic():
    import sympy as sp
    am, bm, ah, bh, m0, h0, t = sp.symbols("alpha_m beta_m alpha_h beta_h m0 h0 t", positive=True)
    gNa, V, VNa = sp.symbols("gNa V VNa", real=True)
    m = am / (am + bm) - (am / (am + bm) - m0) * sp.exp(-(am + bm) * t)
    h = ah / (ah + bh) - (ah / (ah + bh) - h0) * sp.exp(-(ah + bh) * t)
    return {"INa": gNa * m ** 3 * h * (V - VNa)}
