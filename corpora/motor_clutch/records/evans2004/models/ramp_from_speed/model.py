def run(inputs, settings):
    return {"rf": inputs["kf"] * inputs["V"]}


def symbolic():
    import sympy as sp
    kf, V = sp.symbols("kf V", positive=True)
    return {"rf": kf * V}
