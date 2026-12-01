"""Supplementary Eq. A5: ux(0) = 9 b Px Ie / (4 E). Px and E in Pa, b and ux in nm."""


def run(inputs, settings):
    return {"ux": 9.0 * inputs["b"] * inputs["Px"] * inputs["Ie"] / (4.0 * inputs["E"])}


def symbolic():
    import sympy as sp
    Px, b, Ie, E = sp.symbols("Px b Ie E", positive=True)
    return {"ux": 9 * b * Px * Ie / (4 * E)}
