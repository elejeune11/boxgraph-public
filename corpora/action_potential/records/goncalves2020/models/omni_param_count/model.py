def run(inputs, settings):
    return {"total": inputs["n_ss"] + inputs["n_tau"]}


def symbolic():
    import sympy as sp
    n_ss, n_tau = sp.symbols("n_ss n_tau", positive=True)
    return {"total": n_ss + n_tau}
