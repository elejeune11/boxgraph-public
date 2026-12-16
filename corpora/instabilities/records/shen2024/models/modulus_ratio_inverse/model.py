# Sec. 2.1: r_m = mu_s/mu_f, so mu_f/mu_s = 1/r_m.


def run(inputs, settings):
    return {"mu_ratio": 1.0 / inputs["rm"]}


def symbolic():
    import sympy as sp
    rm = sp.Symbol("rm", positive=True)
    return {"mu_ratio": 1 / rm}
