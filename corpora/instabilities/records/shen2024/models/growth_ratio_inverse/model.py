# Sec. 2.1: r_g = g_s/g_f, so g_f/g_s = 1/r_g.


def run(inputs, settings):
    rg = inputs["rg"]
    return {"gf_over_gs": None if rg is None else 1.0 / rg}


def symbolic():
    import sympy as sp
    rg = sp.Symbol("rg", positive=True)
    return {"gf_over_gs": 1 / rg}
