# Voltage dependence of one Table 3 rate A exp(q x V/24): the product q x, in elementary charges.
def run(inputs, settings):
    return {"qx": inputs["q"] * inputs["x"]}


def symbolic():
    import sympy as sp
    q, x = sp.symbols("q x", positive=True)
    return {"qx": q * x}
