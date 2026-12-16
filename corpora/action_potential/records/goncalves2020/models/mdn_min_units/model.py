# K(1 + N + N(N+1)/2) - 1: mixture weights, means and covariance entries of a K-component Gaussian mixture in N dims.
def run(inputs, settings):
    K = inputs["K"]
    N = inputs["N"]
    return {"units": K * (1 + N + N * (N + 1) / 2) - 1}


def symbolic():
    import sympy as sp
    K, N = sp.symbols("K N", positive=True)
    return {"units": K * (1 + N + N * (N + 1) / 2) - 1}
