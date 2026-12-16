# Rate constants of the HH equations at 6.3 degC (p. 519), V in mV (displacement from rest,
# depolarization negative), rates in 1/msec:
#   alpha_n = 0.01 (V+10) / (exp((V+10)/10) - 1)   (12)    beta_n = 0.125 exp(V/80)          (13)
#   alpha_m = 0.1 (V+25) / (exp((V+25)/10) - 1)    (20)    beta_m = 4 exp(V/18)              (21)
#   alpha_h = 0.07 exp(V/20)                        (23)    beta_h = 1 / (exp((V+30)/10) + 1) (24)
# and the steady states and time constants of eqns. (9), (10), (22), (25) and p. 512.
import math


def _lin(x, c):
    return c * (1 - x / 2) if abs(x) < 1e-9 else c * x / math.expm1(x)


def run(inputs, settings):
    V = inputs["V"]
    an = _lin((V + 10) / 10, 0.1)
    bn = 0.125 * math.exp(V / 80)
    am = _lin((V + 25) / 10, 1.0)
    bm = 4 * math.exp(V / 18)
    ah = 0.07 * math.exp(V / 20)
    bh = 1 / (math.exp((V + 30) / 10) + 1)
    return {"alpha_n": an, "beta_n": bn, "n_inf": an / (an + bn), "tau_n": 1 / (an + bn),
            "alpha_m": am, "beta_m": bm, "m_inf": am / (am + bm), "tau_m": 1 / (am + bm),
            "alpha_h": ah, "beta_h": bh, "h_inf": ah / (ah + bh), "tau_h": 1 / (ah + bh)}


def symbolic():
    import sympy as sp
    V = sp.symbols("V", real=True)
    an = sp.Rational(1, 100) * (V + 10) / (sp.exp((V + 10) / 10) - 1)
    bn = sp.Rational(1, 8) * sp.exp(V / 80)
    am = sp.Rational(1, 10) * (V + 25) / (sp.exp((V + 25) / 10) - 1)
    bm = 4 * sp.exp(V / 18)
    ah = sp.Rational(7, 100) * sp.exp(V / 20)
    bh = 1 / (sp.exp((V + 30) / 10) + 1)
    return {"alpha_n": an, "beta_n": bn, "n_inf": an / (an + bn), "tau_n": 1 / (an + bn),
            "alpha_m": am, "beta_m": bm, "m_inf": am / (am + bm), "tau_m": 1 / (am + bm),
            "alpha_h": ah, "beta_h": bh, "h_inf": ah / (ah + bh), "tau_h": 1 / (ah + bh)}
