# n^4 after a voltage step from the steady state at V0 to V (eqns. 6, 8, 9, 10 with the rate
# constants of eqns. 12, 13 at 6.3 degC). V, V0 in mV (displacement from rest, depolarization
# negative), t in msec, rates in 1/msec.
import math


def _alpha_n(V):
    x = (V + 10.0) / 10.0
    return 0.1 * (1 - x / 2) if abs(x) < 1e-9 else 0.1 * x / math.expm1(x)


def _beta_n(V):
    return 0.125 * math.exp(V / 80.0)


def _n_inf(V):
    a = _alpha_n(V)
    return a / (a + _beta_n(V))


def run(inputs, settings):
    V, V0, t = inputs["V"], inputs["V0"], inputs["t"]
    ninf, n0 = _n_inf(V), _n_inf(V0)
    tau = 1.0 / (_alpha_n(V) + _beta_n(V))
    n = ninf - (ninf - n0) * math.exp(-t / tau)
    return {"n4": n ** 4, "n4_inf": ninf ** 4}


def symbolic():
    import sympy as sp
    V, V0, t = sp.symbols("V V0 t", real=True)

    def an(v):
        return sp.Rational(1, 100) * (v + 10) / (sp.exp((v + 10) / 10) - 1)

    def bn(v):
        return sp.Rational(1, 8) * sp.exp(v / 80)

    ninf = an(V) / (an(V) + bn(V))
    n0 = an(V0) / (an(V0) + bn(V0))
    n = ninf - (ninf - n0) * sp.exp(-t * (an(V) + bn(V)))
    return {"n4": n ** 4, "n4_inf": ninf ** 4}
