# fold = new / base.


def run(inputs, settings):
    return {"fold": inputs["k_new"] / inputs["k_base"]}


def symbolic():
    import sympy as sp
    k_new, k_base = sp.symbols("k_new k_base", positive=True)
    return {"fold": k_new / k_base}
