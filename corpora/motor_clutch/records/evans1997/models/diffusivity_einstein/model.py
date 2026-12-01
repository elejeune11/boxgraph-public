# D = kBT/gamma. kT in pN nm (1e-21 J), gamma in N s/m, D in nm^2/s (1e-18 m^2/s).
def run(inputs, settings):
    return {"D": inputs["kT"] * 1e-21 / inputs["gamma"] * 1e18}


def symbolic():
    import sympy as sp
    kT, gamma = sp.symbols("kT gamma", positive=True)
    return {"D": kT * sp.Rational(1, 1000) / gamma}
