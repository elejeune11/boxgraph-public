def run(inputs, settings):
    return {"Z": inputs["N"] * inputs["z"]}


def symbolic():
    import sympy as sp
    N, z = sp.symbols("N z", positive=True)
    return {"Z": N * z}
