# Each point of the averaged trace covers one averaging interval; n points cover n intervals.


def run(inputs, settings):
    return {"t": inputs["n"] * inputs["dt"]}


def symbolic():
    import sympy as sp
    n, dt = sp.symbols("n dt", positive=True)
    return {"t": n * dt}
