import math


def run(inputs, settings):
    # Eq. 1 inverted: the V_h at which h(V) takes the given value; mV throughout
    h = inputs["h"]
    return {"Vh": inputs["V"] + 7.0 * math.log(1.0 / h - 1.0)}


def symbolic():
    import sympy as sp
    h, V = sp.symbols("h V", positive=True)
    return {"Vh": V + 7 * sp.log(1 / h - 1)}
