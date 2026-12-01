import math

# nN/um / um = nN/um^2 = 1e-9 N / 1e-12 m^2 = 1 kPa


def run(inputs, settings):
    return {"Eeff": 9.0 * inputs["k"] / (4.0 * math.pi * inputs["a"])}


def symbolic():
    import sympy as sp
    k, a = sp.symbols("k a", positive=True)
    return {"Eeff": 9 * k / (4 * sp.pi * a)}
