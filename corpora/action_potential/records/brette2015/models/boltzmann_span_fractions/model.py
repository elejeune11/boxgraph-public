# Boltzmann activation p(V) = 1/(1 + exp((V1/2 - V)/ka)), evaluated at V1/2 -/+ n ka/2.
# The span is taken symmetric about half activation (27% and 73% are symmetric about 50%).
import math


def _p(u):
    """Open fraction at an offset u = (V - V1/2)/ka."""
    return 1.0 / (1.0 + math.exp(-u))


def run(inputs, settings):
    half = inputs["n"] / 2.0
    return {"p_lo": 100.0 * _p(-half), "p_hi": 100.0 * _p(half)}


def symbolic():
    import sympy as sp
    n = sp.symbols("n", positive=True)
    return {"p_lo": 100 / (1 + sp.exp(n / 2)), "p_hi": 100 / (1 + sp.exp(-n / 2))}
