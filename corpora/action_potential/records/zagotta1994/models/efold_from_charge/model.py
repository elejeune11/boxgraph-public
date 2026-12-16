def run(inputs, settings):
    return {"s": inputs["VT"] / inputs["z"]}


def symbolic():
    import sympy as sp
    VT, z = sp.symbols("VT z", positive=True)
    return {"s": VT / z}
