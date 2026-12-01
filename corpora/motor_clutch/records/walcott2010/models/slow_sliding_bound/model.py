# V = a v / k0d solved for v: v = V k0d / a.  (1/s)/(1/nm) = nm/s.


def run(inputs, settings):
    return {"v": inputs["V"] * inputs["k0d"] / inputs["a"]}


def symbolic():
    import sympy as sp
    V, a, k0d = sp.symbols("V a k0d", positive=True)
    return {"v": V * k0d / a}
