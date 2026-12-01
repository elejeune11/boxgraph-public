import math


def run(inputs, settings):
    ku = inputs["ku0"] * math.exp(inputs["F"] / inputs["Fu"])  # talin_WT_model.m line 300
    return {"ku": min(ku, settings.get("rate_cap", 100.0))}  # line 304


def symbolic():
    import sympy as sp
    ku0, Fu, F = sp.symbols("ku0 Fu F", positive=True)
    return {"ku": sp.Min(ku0 * sp.exp(F / Fu), 100)}  # the cap of line 304 at its value
