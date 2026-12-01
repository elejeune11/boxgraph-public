KB = 1.380649e-23   # J/K


def run(inputs, settings):
    return {"w": inputs["Wmax"] * 1e-15 / (inputs["n"] * KB * inputs["T"])}


def symbolic():
    import sympy as sp
    Wmax, n, T = sp.symbols("Wmax n T", positive=True)
    return {"w": Wmax * sp.Float("1e-15") / (n * sp.Float("1.380649e-23") * T)}
