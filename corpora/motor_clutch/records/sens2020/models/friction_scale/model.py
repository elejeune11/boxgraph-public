def run(inputs, settings):
    return {"scale": inputs["a0"] / inputs["L"]}


def symbolic():
    import sympy as sp
    a0, L = sp.symbols("a0 L", positive=True)
    return {"scale": a0 / L}
