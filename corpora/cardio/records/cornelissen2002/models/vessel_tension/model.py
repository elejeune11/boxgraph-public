# Eqs. 3, 4 and A1 of Cornelissen et al. 2002 for one vessel unit, as printed; the Laplace tension
# normalized as in Fig. 2 (P/100 times d*). Variants set TMAX_FACTOR.
import math

TMAX_FACTOR = 1.0


def parts(inputs, factor):
    s, da = inputs["dstar"], inputs["danat"]
    tmaxtop = inputs["aT"] * math.exp(-0.5 * (math.log(da / inputs["x0T"]) / inputs["bT"]) ** 2)  # A1
    b, dm = inputs["b"], inputs["dm"]
    e0 = math.exp(-b * dm * dm)
    tmax = factor * tmaxtop * (math.exp(-b * (s - dm) ** 2) - e0) / (1.0 - e0)  # Eq. 4
    tpas = 0.227 * (s - 0.705) / (1.07 - s) * s  # Eq. 3
    return {"T_pas": tpas, "T_sum": tpas + tmax, "T_lap": inputs["P"] / 100.0 * s}


def run(inputs, settings):
    return parts(inputs, TMAX_FACTOR)


def symbolic():
    import sympy as sp
    s, da, P, b, dm, aT, bT, x0T = sp.symbols("dstar danat P b dm aT bT x0T", positive=True)
    tmaxtop = aT * sp.exp(-sp.Rational(1, 2) * (sp.log(da / x0T) / bT) ** 2)
    e0 = sp.exp(-b * dm ** 2)
    tpas = sp.Float(0.227) * (s - sp.Float(0.705)) / (sp.Float(1.07) - s) * s
    tmax = tmaxtop * (sp.exp(-b * (s - dm) ** 2) - e0) / (1 - e0)
    return {"T_pas": tpas, "T_sum": tpas + tmax, "T_lap": P / 100 * s}
