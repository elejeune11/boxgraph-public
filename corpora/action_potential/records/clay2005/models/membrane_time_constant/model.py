# tau = R C of a passive membrane (p. 75 gives both the resistance and the time constant). kohm cm^2 x uF/cm^2 = ms.
def run(inputs, settings):
    return {"tau": inputs["R"] * inputs["C"]}


def symbolic():
    import sympy as sp
    R, C = sp.symbols("R C", positive=True)
    return {"tau": R * C}
