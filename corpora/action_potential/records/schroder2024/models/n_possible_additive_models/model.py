# Possible models of an additive model class: any non-empty subset of the N - Nn function components
# (the walk on the prior graph of Fig. 3a passes at least one function component before a noise node;
# every model vector of Fig. 3b has at least two components), times exactly one of the Nn mutually
# exclusive noise components (Table S4 caption).


def run(inputs, settings):
    n = int(round(inputs["N"]))
    nn = int(round(inputs["Nn"]))
    return {"n_models": float((2 ** (n - nn) - 1) * nn)}


def symbolic():
    import sympy as sp
    N, Nn = sp.symbols("N Nn", positive=True)
    return {"n_models": (2 ** (N - Nn) - 1) * Nn}
