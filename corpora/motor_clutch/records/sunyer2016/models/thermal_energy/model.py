KB = 1.380649e-23  # J/K, exact (SI 2019)


def run(inputs, settings):
    return {"kBT": KB * inputs["T"]}


def symbolic():
    import sympy as sp
    T = sp.symbols("T", positive=True)
    return {"kBT": KB * T}
