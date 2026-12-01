# Traction term of Eq. 1: T = zeta Nadh V. pN*s/nm * 1/um^2 * nm/s = pN/um^2.
def run(inputs, settings):
    return {"T": inputs["zeta"] * inputs["Nadh"] * inputs["V"]}


def symbolic():
    import sympy as sp
    zeta, Nadh, V = sp.symbols("zeta Nadh V", positive=True)
    return {"T": zeta * Nadh * V}
