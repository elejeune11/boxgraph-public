# Grayscale level of the k-th domain (k = 0 .. N-1) when N levels span [0, 1]
# in increments of 1/(N-1), as the paper describes in words.


def run(inputs, settings):
    N = inputs["N"]
    k = inputs["k"]
    return {"g": k / (N - 1)}


def symbolic():
    import sympy as sp
    N, k = sp.symbols("N k", positive=True)
    return {"g": k / (N - 1)}
