"""Instantaneous stiffness of the SLS substrate: 1/J_k(0) = k1 + k2 (Eq. 5 at t = 0)."""


def run(inputs, settings):
    return {"k0": inputs["k1"] + inputs["k2"]}


def symbolic():
    import sympy as sp
    k1, k2 = sp.symbols("k1 k2", positive=True)
    return {"k0": k1 + k2}
