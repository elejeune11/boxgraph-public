def run(inputs, settings):
    return {"ratio": inputs["kx"] / inputs["ky"]}


def symbolic():
    import sympy as sp
    kx, ky = sp.symbols("kx ky", positive=True)
    return {"ratio": kx / ky}
