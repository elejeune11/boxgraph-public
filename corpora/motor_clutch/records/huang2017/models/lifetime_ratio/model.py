def run(inputs, settings):
    return {"ratio": inputs["tau_m"] / inputs["tau_p"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("tau_m tau_p", positive=True)
    return {"ratio": a / b}
