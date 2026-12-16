def run(inputs, settings):
    return {"n": inputs["Lx"] * inputs["Ly"] * inputs["Lz"] / inputs["h"] ** 3}


def symbolic():
    import sympy as sp
    Lx, Ly, Lz, h = sp.symbols("Lx Ly Lz h", positive=True)
    return {"n": Lx * Ly * Lz / h**3}
