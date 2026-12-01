"""Relaxation timescale of the SLS substrate, tau_s = eta / ka (SI p. 32).
Units: eta in pN*s/nm, ka in pN/nm, tau_s in s."""


def run(inputs, settings):
    return {"tau_s": inputs["eta"] / inputs["ka"]}


def symbolic():
    import sympy as sp
    eta, ka = sp.symbols("eta ka", positive=True)
    return {"tau_s": eta / ka}
