def run(inputs, settings):
    return {"Re": inputs["rho"] * inputs["U"] * inputs["Le"] / inputs["mu"]}


def symbolic():
    import sympy as sp
    rho, U, Le, mu = sp.symbols("rho U Le mu", positive=True)
    return {"Re": rho * U * Le / mu}
