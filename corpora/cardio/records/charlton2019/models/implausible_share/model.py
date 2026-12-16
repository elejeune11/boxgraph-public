def run(inputs, settings):
    return {"pct": 100.0 * (inputs["per_age"] - inputs["n_plausible"]) / inputs["implausible"]}


def symbolic():
    import sympy as sp
    per_age, n_plausible, implausible = sp.symbols("per_age n_plausible implausible", positive=True)
    return {"pct": 100 * (per_age - n_plausible) / implausible}
