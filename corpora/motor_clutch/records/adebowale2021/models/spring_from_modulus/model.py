"""Spring constant of a substrate under a circular adhesion of radius 1 um: k = c E
(SI p. 30, "k = 1E" with k in nN/um and E in kPa, so c = 1 um).
Units: c in um, E in kPa, k in pN/nm (1 kPa * 1 um = 1 nN/um = 1 pN/nm)."""


def run(inputs, settings):
    return {"k": inputs["c"] * inputs["E"]}


def symbolic():
    import sympy as sp
    c, E = sp.symbols("c E", positive=True)
    return {"k": c * E}
