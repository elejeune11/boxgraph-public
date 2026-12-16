# p = 100 k / N, in percent.


def run(inputs, settings):
    return {"p": 100.0 * inputs["k"] / inputs["N"]}


def symbolic():
    import sympy as sp
    k, N = sp.symbols("k N", positive=True)
    return {"p": 100 * k / N}
