# tau_h of the Hodgkin-Huxley (1952) equations, as this paper modifies them.
# With v = V - E0 the depolarization from rest (mV), at T_ref and in 1/msec:
#   alpha_h = 0.07 exp(-v/20),  beta_h = 1/(exp((30 - v)/10) + 1)
# Both are divided by `divisor` and multiplied by q10_h^((T - T_ref)/10).
# The constants of the two rate expressions are those of the 1952 paper, which this paper cites and does not print.
import math


def run(inputs, settings):
    v = inputs["V"] - inputs["E0"]
    phi = inputs["q10_h"] ** ((inputs["T"] - inputs["T_ref"]) / 10) / inputs["divisor"]
    a = 0.07 * math.exp(-v / 20)
    b = 1 / (math.exp((30 - v) / 10) + 1)
    return {"tau_h": 1 / (phi * (a + b))}


def symbolic():
    import sympy as sp
    V, E0, T, T_ref = sp.symbols("V E0 T T_ref", real=True)
    q10_h, divisor = sp.symbols("q10_h divisor", positive=True)
    v = V - E0
    a = sp.Rational(7, 100) * sp.exp(-v / 20)
    b = 1 / (sp.exp((30 - v) / 10) + 1)
    return {"tau_h": divisor / (q10_h ** ((T - T_ref) / 10) * (a + b))}
