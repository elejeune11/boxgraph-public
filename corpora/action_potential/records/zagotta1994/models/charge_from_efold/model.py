def run(inputs, settings):
    return {"z": inputs["VT"] / inputs["s"]}


def symbolic():
    import sympy as sp
    VT, s = sp.symbols("VT s", positive=True)
    return {"z": VT / s}
