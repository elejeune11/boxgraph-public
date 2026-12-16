def run(inputs, settings):
    # V -> mV is 1e3
    return {"dV": inputs["v4"] * inputs["Cc"] / inputs["C"] * 1e3}


def symbolic():
    import sympy as sp
    v4, Cc, C = sp.symbols("v4 Cc C", positive=True)
    return {"dV": v4 * Cc / C * 1000}
