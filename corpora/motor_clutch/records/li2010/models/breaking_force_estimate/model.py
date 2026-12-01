# f = kT / x; angstrom -> nm is 0.1.


def run(inputs, settings):
    return {"f_b": inputs["kT"] / (0.1 * inputs["x_ts"])}


def symbolic():
    import sympy as sp
    kT, x_ts = sp.symbols("kT x_ts", positive=True)
    return {"f_b": kT / (x_ts / 10)}
