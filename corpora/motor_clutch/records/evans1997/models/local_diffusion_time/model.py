# The paper: the characteristic time for diffusion past local barriers is "reduced to ~8 ps based
# on the spring stiffness (i.e., kBT/ks ~ (0.04 nm)^2)": a diffusion time ell^2/D, like tD = xa xts/D.
def run(inputs, settings):
    return {"t": inputs["ell"] ** 2 / inputs["D"] * 1e12}


def symbolic():
    import sympy as sp
    ell, D = sp.symbols("ell D", positive=True)
    return {"t": ell**2 / D * 10**12}
