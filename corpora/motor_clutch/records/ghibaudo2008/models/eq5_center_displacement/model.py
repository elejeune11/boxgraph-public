def run(inputs, settings):
    return {"ux": 9.0 * inputs["P"] * inputs["a"] / (4.0 * inputs["E"])}


def symbolic():
    import sympy as sp
    P, a, E = sp.symbols("P a E", positive=True)
    return {"ux": 9 * P * a / (4 * E)}
