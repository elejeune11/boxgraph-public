KB_PN_NM_PER_K = 1.380649e-23 * 1e21  # J/K -> pN*nm/K


def run(inputs, settings):
    return {"kBT": KB_PN_NM_PER_K * inputs["T"]}


def symbolic():
    import sympy as sp
    T = sp.symbols("T", positive=True)
    return {"kBT": sp.Float(KB_PN_NM_PER_K) * T}
