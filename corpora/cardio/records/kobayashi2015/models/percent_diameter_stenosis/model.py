def run(inputs, settings):
    return {"DS": 100.0 * (1.0 - inputs["MLD"] / inputs["RD"])}


def symbolic():
    import sympy as sp
    MLD, RD = sp.symbols("MLD RD", positive=True)
    return {"DS": 100 * (1 - MLD / RD)}
