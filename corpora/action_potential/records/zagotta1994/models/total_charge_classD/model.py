def run(inputs, settings):
    zx = inputs["za"] + inputs["zb"]
    zy = inputs["zg"] + inputs["zd"]
    return {"Z": inputs["N"] * (zx + zy)}


def symbolic():
    import sympy as sp
    N, za, zb, zg, zd = sp.symbols("N za zb zg zd", positive=True)
    return {"Z": N * (za + zb + zg + zd)}
