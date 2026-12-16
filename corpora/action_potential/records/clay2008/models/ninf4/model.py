# n_oo^4(V) of the HH (1952d) K+ gate as written in this paper (p. 4, Appendix A): V in mV (absolute,
# rest near -60 mV), rates in 1/ms. V_o = 80 mV is HH's; the revision changes only V_o.
import math


def alpha_n(V):
    x = V + 50.0
    if abs(x) < 1e-7:
        return 0.1  # limit -0.01 x / (exp(-0.1 x) - 1) -> 0.1
    return -0.01 * x / (math.exp(-0.1 * x) - 1.0)


def beta_n(V, Vo):
    return 0.125 * math.exp(-(V + 60.0) / Vo)


def n_inf(V, Vo):
    a = alpha_n(V)
    return a / (a + beta_n(V, Vo))


def run(inputs, settings):
    return {"n4": n_inf(inputs["V"], inputs["Vo"]) ** 4}


def symbolic():
    import sympy as sp
    V, Vo = sp.symbols("V Vo", real=True)
    a = -sp.Rational(1, 100) * (V + 50) / (sp.exp(-sp.Rational(1, 10) * (V + 50)) - 1)
    b = sp.Rational(1, 8) * sp.exp(-(V + 60) / Vo)
    return {"n4": (a / (a + b)) ** 4}
