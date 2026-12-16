def run(inputs, settings):
    return {"MR": inputs["Pd"] / inputs["APV"]}


def symbolic():
    import sympy as sp
    Pd, APV = sp.symbols("Pd APV", positive=True)
    return {"MR": Pd / APV}
