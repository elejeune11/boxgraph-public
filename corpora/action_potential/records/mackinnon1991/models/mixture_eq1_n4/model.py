"""Eqs. 1 and 2 with the five species of a tetramer (i = 0..4 mutant subunits).

f_wt = 1 - f_mut is taken from the definition of f_wt and f_mut as the fractions
of wild-type and mutant subunits (they are the only two kinds).
"""

from math import comb


def run(inputs, settings):
    n = int(round(inputs["n"]))
    if n != 4:
        raise ValueError("this model has the five inhibition constants of a tetramer; n must be 4")
    fm = inputs["fmut"]
    fw = 1.0 - fm
    T = inputs["T"]
    K = [inputs["K0"], inputs["K1"], inputs["K2"], inputs["K3"], inputs["K4"]]
    U = 0.0
    for i in range(n + 1):
        F = comb(n, i) * fm**i * fw ** (n - i)
        U += F * K[i] / (K[i] + T)
    return {"Umix": U}
