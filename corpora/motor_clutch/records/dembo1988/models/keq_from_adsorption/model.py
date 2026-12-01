def run(inputs, settings):
    return {"Keq": inputs["Kadsorp"] / inputs["a"]}


def symbolic():
    import sympy as sp
    Kadsorp, a = sp.symbols("Kadsorp a", positive=True)
    return {"Keq": Kadsorp / a}
