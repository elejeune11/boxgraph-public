def run(inputs, settings):
    return {"total": 2.0 * inputs["d_nh3"] + 2.0 * inputs["d_rb"]}


def symbolic():
    import sympy as sp

    d_nh3, d_rb = sp.symbols("d_nh3 d_rb", positive=True)
    return {"total": 2 * d_nh3 + 2 * d_rb}
