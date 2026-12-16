def run(inputs, settings):
    n = inputs["per_age"]
    return {"pct": 100.0 * (n - inputs["n_plausible"]) / n}


def symbolic():
    import sympy as sp
    per_age, n_plausible = sp.symbols("per_age n_plausible", positive=True)
    return {"pct": 100 * (per_age - n_plausible) / per_age}
