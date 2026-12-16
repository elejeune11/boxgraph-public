# Appendix (pp. 101-102): squid-axon m, h, n functions with the voltage shifts MSHFT, HSHFT, NSHFT.
# Vm in mV (membrane potential, depolarization positive, squid rest at -60 mV); times in ms.
# tau = (1/phi) / (alpha + beta) for m and h, (tn_factor/phi) / (alpha + beta) for n (phi = 3.8, p. 101).
import math


def _vtrap(x, k):
    """x / (exp(x/k) - 1), with its limit k at x = 0."""
    if abs(x) < 1e-9:
        return k
    return x / math.expm1(x / k)


def alpha_beta(V, MSHFT, HSHFT, NSHFT):
    # alpha_m = -0.1 (Vm + 35 + MSHFT) / {exp[-(Vm + 35 + MSHFT)/10] - 1}
    am = 0.1 * _vtrap(-(V + 35 + MSHFT), 10)
    bm = 4 * math.exp(-(V + 60 + MSHFT) / 18)
    ah = 0.07 * math.exp(-(V + 60 + HSHFT) / 20)
    bh = 1 / (math.exp(-(V + 30 + HSHFT) / 10) + 1)
    # alpha_n = -0.01 (Vm + 50 + NSHFT) / {exp[-(Vm + 50 + NSHFT)/10] - 1}
    an = 0.01 * _vtrap(-(V + 50 + NSHFT), 10)
    bn = 0.125 * math.exp(-(V + 60 + NSHFT) / 80)
    return am, bm, ah, bh, an, bn


def gates(V, MSHFT, HSHFT, NSHFT, phi, tn_factor):
    am, bm, ah, bh, an, bn = alpha_beta(V, MSHFT, HSHFT, NSHFT)
    return {
        "m_inf": am / (am + bm), "tau_m": (1 / phi) / (am + bm),
        "h_inf": ah / (ah + bh), "tau_h": (1 / phi) / (ah + bh),
        "n_inf": an / (an + bn), "tau_n": (tn_factor / phi) / (an + bn),
    }


def run(inputs, settings):
    return gates(inputs["V"], inputs["MSHFT"], inputs["HSHFT"], inputs["NSHFT"], inputs["phi"],
                 inputs["tn_factor"])
