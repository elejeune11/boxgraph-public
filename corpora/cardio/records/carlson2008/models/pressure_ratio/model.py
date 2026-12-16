def run(inputs, settings):
    return {"ratio": inputs["P_hi"] / inputs["P_lo"]}


def symbolic():
    import sympy as sp
    P_hi, P_lo = sp.symbols("P_hi P_lo", positive=True)
    return {"ratio": P_hi / P_lo}
