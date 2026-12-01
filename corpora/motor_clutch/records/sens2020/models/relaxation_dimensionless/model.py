def run(inputs, settings):
    return {"taubar": inputs["tau"] * inputs["koff0"]}


def symbolic():
    import sympy as sp
    t, k = sp.symbols("tau koff0", positive=True)
    return {"taubar": t * k}
