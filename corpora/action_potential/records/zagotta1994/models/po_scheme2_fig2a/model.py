# Scheme II (four independent identical transitions + a concerted transition L), equilibrium Po by
# Eq. 1 scaled to its maximum L/(1+L). As in fig2a_boltzmann_power_fit, K0 of a curve with L other
# than the reference is set so the scaled low-voltage limit, (1+L) K0^4 K^4-ish, matches the
# reference trace: (1+L) K0^4 = (1+L_ref) K0_ref^4.
import math


def run(inputs, settings):
    L, Lr, K0r = inputs["L"], inputs["L_ref"], inputs["K0_ref"]
    K0 = K0r * ((1.0 + Lr) / (1.0 + L)) ** (1.0 / 4)   # fourth root: K enters the limiting Po as K^4 (four transitions)
    K = K0 * math.exp(inputs["zs"] * inputs["V"] / inputs["VT"])
    w = [1.0, 4 * K, 6 * K**2, 4 * K**3, K**4, L * K**4]
    return {"Po": w[5] / sum(w) / (L / (1.0 + L))}
