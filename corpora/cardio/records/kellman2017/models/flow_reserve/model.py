def run(inputs, settings):
    return {"MFR": inputs["F_stress"] / inputs["F_rest"]}


def symbolic():
    import sympy as sp
    F_stress, F_rest = sp.symbols("F_stress F_rest", positive=True)
    return {"MFR": F_stress / F_rest}
