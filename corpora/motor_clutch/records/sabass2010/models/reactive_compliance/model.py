"""r = kappa x_b / kB T."""


def run(inputs, settings):
    return {"r": inputs["kappa"] * inputs["xb"] / inputs["kT"]}   # pN/nm * nm / (pN nm) = 1/nm


def symbolic():
    import sympy as sp
    kappa, xb, kT = sp.symbols("kappa xb kT", positive=True)
    return {"r": kappa * xb / kT}
