def run(inputs, settings):
    return {"P": inputs["D"] / inputs["L"]}


def symbolic():
    import sympy as sp
    D, L = sp.symbols("D L", positive=True)
    return {"P": D / L}
