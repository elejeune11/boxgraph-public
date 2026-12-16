"""Eq. 3 with R restricted to i = n-2 and n-1, as in the Fig. 3a legend.

f_wt = 1 - f_mut (the two subunit kinds). Concentrations in nM.
"""

from math import comb


def parts(n, fm, Kn, Kn1, Kn2, T):
    fw = 1.0 - fm
    R = 0.0
    for i, K in ((n - 2, Kn2), (n - 1, Kn1)):
        F = comb(n, i) * fm**i * fw ** (n - i)
        R += F * K / (K + T)
    U = R + fm**n * Kn / (Kn + T)
    return U, R


def run(inputs, settings):
    n = int(round(inputs["n"]))
    U, R = parts(n, inputs["fmut"], inputs["Kn"], inputs["Kn1"], inputs["Kn2"], inputs["T"])
    return {"Umix": U, "R": R}
