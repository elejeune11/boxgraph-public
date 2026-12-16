def run(inputs, settings):
    return {"Re": inputs["rho"] * inputs["U"] * inputs["d"] / inputs["mu"]}


def symbolic():
    import sympy as sp
    rho, U, d, mu = sp.symbols("rho U d mu", positive=True)
    return {"Re": rho * U * d / mu}
