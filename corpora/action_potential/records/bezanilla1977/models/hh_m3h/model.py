# m^3 h at constant potential, closed form. Rates in 1/ms, time in ms, current in mA/cm2.
import math


def gate(alpha, beta, start, t):
    total = alpha + beta
    if total == 0:
        return start
    steady = alpha / total
    return steady + (start - steady) * math.exp(-total * t)


def open_fraction(inputs, t):
    m = gate(inputs["alpha_m"], inputs["beta_m"], inputs["m0"], t)
    h = gate(inputs["alpha_h"], inputs["beta_h"], inputs["h0"], t)
    return m ** 3 * h


def run(inputs, settings):
    return {"I": inputs["Ibar"] * open_fraction(inputs, inputs["t"])}


def symbolic():
    import sympy as sp
    t, am, bm, ah, bh, m0, h0, Ibar = sp.symbols("t alpha_m beta_m alpha_h beta_h m0 h0 Ibar", real=True)
    m = am / (am + bm) + (m0 - am / (am + bm)) * sp.exp(-(am + bm) * t)
    h = ah / (ah + bh) + (h0 - ah / (ah + bh)) * sp.exp(-(ah + bh) * t)
    return {"I": Ibar * m ** 3 * h}
