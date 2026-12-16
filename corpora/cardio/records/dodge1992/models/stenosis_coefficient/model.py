# c = k (QN/AN)^2 with QN/AN in cm^3/s per mm^2: v [cm/s] * 1 cm^2 / 100 mm^2 = v/100.
# k in mmHg*s^2*mm^4/cm^6, so k (v/100)^2 is in mmHg.


def run(inputs, settings):
    return {"c": inputs["k"] * (inputs["v"] / 100.0) ** 2}


def symbolic():
    import sympy as sp
    k, v = sp.symbols("k v", positive=True)
    return {"c": k * (v / 100) ** 2}
