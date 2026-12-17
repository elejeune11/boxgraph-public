# Port (our code) of the gate rate equations of hodgkin_huxley_1952.cellml:
#   alpha_m  lines 180-216   alpha_m = -am_k (V + am_v1) / (exp(-(V + am_v2)/am_s) - 1)
#   beta_m   lines 217-239   beta_m  = bm_a exp(-(V + bm_v)/bm_s)
#   alpha_h  lines 276-298   alpha_h = ah_a exp(-(V + ah_v)/ah_s)
#   beta_h   lines 299-325   beta_h  = bh_a / (exp(-(V + bh_v)/bh_s) + 1)
#   alpha_n  lines 400-437   alpha_n = -an_k (V + an_v1) / (exp(-(V + an_v2)/an_s) - 1)
#   beta_n   lines 438-457   beta_n  = bn_a exp((V + bn_v)/bn_s)        (as written: no minus sign)
# V is the file's membrane potential (mV, depolarization positive, rest E_R = -75 mV). The port takes
# the potential as the paper's displacement V_disp (depolarization negative, 0 at rest), so that it can
# be swept over the paper's tables and curves; the conversion V = E_R - V_disp is ours, not the file's.
# The file has no temperature factor: its rates are the paper's 6.3 degC rates.
# Steady states and time constants x_inf = a/(a+b), tau = 1/(a+b) are not in the file (it integrates
# the gates); they are computed here from its rates for comparison with the paper.
import math

BN_SIGN = 1.0   # +1: beta_n as written in the file; the variant cellml_rates_bn_sign sets -1


def _ratio(k, v1, v2, s, V):
    """-k (V + v1) / (exp(-(V + v2)/s) - 1), the removable singularity handled where v1 == v2."""
    x = -(V + v2) / s
    if v1 == v2 and abs(x) < 1e-9:
        return k * s * (1 + x / 2)
    return -k * (V + v1) / math.expm1(x)


def rates(p, V, bn_sign=BN_SIGN):
    am = _ratio(p["am_k"], p["am_v1"], p["am_v2"], p["am_s"], V)
    bm = p["bm_a"] * math.exp(-(V + p["bm_v"]) / p["bm_s"])
    ah = p["ah_a"] * math.exp(-(V + p["ah_v"]) / p["ah_s"])
    bh = p["bh_a"] / (math.exp(-(V + p["bh_v"]) / p["bh_s"]) + 1)
    an = _ratio(p["an_k"], p["an_v1"], p["an_v2"], p["an_s"], V)
    bn = p["bn_a"] * math.exp(bn_sign * (V + p["bn_v"]) / p["bn_s"])
    return am, bm, ah, bh, an, bn


def evaluate(inputs, bn_sign):
    V = inputs["E_R"] - inputs["V_disp"]
    am, bm, ah, bh, an, bn = rates(inputs, V, bn_sign)
    return {"alpha_m": am, "beta_m": bm, "m_inf": am / (am + bm), "tau_m": 1 / (am + bm),
            "alpha_h": ah, "beta_h": bh, "h_inf": ah / (ah + bh), "tau_h": 1 / (ah + bh),
            "alpha_n": an, "beta_n": bn, "n_inf": an / (an + bn), "tau_n": 1 / (an + bn)}


def run(inputs, settings):
    return evaluate(inputs, BN_SIGN)
