def run(inputs, settings):
    t0, t1 = inputs["t_full"], inputs["t_reduced"]
    return {"reduction": (t1 - t0) / t0 * 100.0}


def symbolic():
    import sympy as sp
    t_full, t_reduced = sp.symbols("t_full t_reduced", positive=True)
    return {"reduction": (t_reduced - t_full) / t_full * 100}
