# Number of possible combinations of N binary model components (p. 6, Fig. S4): 2^N.


def run(inputs, settings):
    return {"n_comb": 2.0 ** inputs["N"]}


def symbolic():
    import sympy as sp
    N = sp.symbols("N", positive=True)
    return {"n_comb": 2 ** N}
