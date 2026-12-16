"""Left-hand side of Eq. 5: ln(U_mix/U_mut) / ln(f_mut)."""

import math


def run(inputs, settings):
    return {"n_est": math.log(inputs["Umix"] / inputs["Umut"]) / math.log(inputs["fmut"])}


def symbolic():
    import sympy as sp

    fmut, Umix, Umut = sp.symbols("fmut Umix Umut", positive=True)
    return {"n_est": sp.log(Umix / Umut) / sp.log(fmut)}
