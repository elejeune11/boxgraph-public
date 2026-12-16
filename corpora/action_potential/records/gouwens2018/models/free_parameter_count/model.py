def run(inputs, settings):
    return {"n_free": inputs["n_active"] + inputs["n_Ca"] + inputs["n_leak"]}


def symbolic():
    import sympy as sp
    a, c, leak = sp.symbols("n_active n_Ca n_leak", positive=True)
    return {"n_free": a + c + leak}
