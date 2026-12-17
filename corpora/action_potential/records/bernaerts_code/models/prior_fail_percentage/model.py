"""Share of prior simulations with an undefined feature, from the total and the defined count."""


def run(inputs, settings):
    n, k = inputs["n_total"], inputs["n_defined"]
    return {"fails": 100.0 * (n - k) / n}


def symbolic():
    import sympy as sp
    n, k = sp.symbols("n_total n_defined", positive=True)
    return {"fails": 100 * (n - k) / n}
