def run(inputs, settings):
    return {"pct": 100.0 * inputs["after"] / inputs["before"]}


def symbolic():
    import sympy as sp
    before, after = sp.symbols("before after", positive=True)
    return {"pct": 100 * after / before}
