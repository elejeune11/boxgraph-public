# Sec. 3: nominal strain eps = g/(1 + g) in film and substrate, with g_s = r_g g_f (r_g = g_s/g_f, Sec. 2.1).


def run(inputs, settings):
    gf, rg = inputs["gf"], inputs["rg"]
    gs = rg * gf
    return {"eps_f": gf / (1 + gf), "eps_s": gs / (1 + gs)}


def symbolic():
    import sympy as sp
    gf, rg = sp.symbols("gf rg", positive=True)
    return {"eps_f": gf / (1 + gf), "eps_s": rg * gf / (1 + rg * gf)}
