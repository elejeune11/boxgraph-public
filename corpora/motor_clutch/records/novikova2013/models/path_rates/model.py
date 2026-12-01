import math


def run(inputs, settings):
    kc = inputs["k0"] * math.exp(inputs["phi_c"])
    ks = inputs["k0"] * math.exp(-inputs["phi_s"])
    return {"kc": kc, "ks": ks, "ratio": kc / ks}


def symbolic():
    import sympy as sp
    phi_c, phi_s, k0 = sp.symbols("phi_c phi_s k0", positive=True)
    kc, ks = k0 * sp.exp(phi_c), k0 * sp.exp(-phi_s)
    return {"kc": kc, "ks": ks, "ratio": kc / ks}
