# Equilibrium of x4 - x3 - x2 - x1 - x1z with r = a/b per activation step and K = kappa/lambda.
# Relative to x4: x3 = r, x2 = r^2, x1 = r^3, x1z = K r^3.
import math

from scipy.optimize import brentq


def run(inputs, settings):
    dep = inputs["V"] - inputs["V_rest"]  # depolarization from rest, positive
    u = (inputs["am_offset"] - dep) / inputs["am_scale"]
    ratio = 1.0 - u / 2 if abs(u) < 1e-9 else u / math.expm1(u)
    am = inputs["am_coef"] * inputs["am_scale"] * ratio
    bm = inputs["bm_coef"] * math.exp(-dep / inputs["bm_scale"])
    m3 = (am / (am + bm)) ** 3

    def x1_minus_m3(log_r):
        r = math.exp(log_r)
        return r ** 3 / (1 + r + r ** 2 + r ** 3) - m3

    r = math.exp(brentq(x1_minus_m3, -28.0, 28.0, xtol=1e-13))
    closed_and_open = 1 + r + r ** 2 + r ** 3
    return {"not_inactivated": closed_and_open / (closed_and_open + inputs["K"] * r ** 3), "m3": m3, "a_over_b": r}
