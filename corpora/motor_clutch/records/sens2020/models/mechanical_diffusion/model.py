def run(inputs, settings):
    # zeta [Pa*s/um] = 1e6 Pa*s/m; D [m^2/s] = k/zeta; 1 m^2/s = 1e12 um^2/s
    return {"D": inputs["k"] / (inputs["zeta"] * 1e6) * 1e12}


def symbolic():
    import sympy as sp
    k, z = sp.symbols("k zeta", positive=True)
    return {"D": k / (z * 10**6) * 10**12}
