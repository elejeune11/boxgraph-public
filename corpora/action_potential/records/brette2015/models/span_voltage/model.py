# Delta V = n * ka, both in mV.


def run(inputs, settings):
    return {"dV": inputs["n"] * inputs["ka"]}


def symbolic():
    import sympy as sp
    n, ka = sp.symbols("n ka", positive=True)
    return {"dV": n * ka}
