# Eq. S4: vp = v*p (Afree/Atot).


def run(inputs, settings):
    return {"vp": inputs["vp_max"] * inputs["Afree"] / inputs["Atot"]}


def symbolic():
    import sympy as sp
    vp_max, Afree, Atot = sp.symbols("vp_max Afree Atot", positive=True)
    return {"vp": vp_max * Afree / Atot}
