# ks = E Lmesh. 1 kPa x 1 um = 1e3 N/m^2 x 1e-6 m = 1e-3 N/m = 1 pN/nm.


def run(inputs, settings):
    return {"ks": inputs["E"] * inputs["Lmesh"]}


def symbolic():
    import sympy as sp
    E, Lmesh = sp.symbols("E Lmesh", positive=True)
    return {"ks": E * Lmesh}
