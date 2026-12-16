"""Success rate = analysable segments / investigated segments, as a fraction."""


def run(inputs, settings):
    return {"rate": inputs["n_ok"] / inputs["n_all"]}


def symbolic():
    import sympy as sp
    n_ok, n_all = sp.symbols("n_ok n_all", positive=True)
    return {"rate": n_ok / n_all}
