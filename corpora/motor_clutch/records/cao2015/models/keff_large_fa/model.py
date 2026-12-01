# keff ~ 1/L, printed without a prefactor: written with a prefactor of 1 (pN, with L in nm).


def run(inputs, settings):
    return {"keff": 1.0 / inputs["L"]}


def symbolic():
    import sympy as sp
    L = sp.symbols("L", positive=True)
    return {"keff": 1 / L}
