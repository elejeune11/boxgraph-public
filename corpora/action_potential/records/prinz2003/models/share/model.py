def run(inputs, settings):
    return {"pct": 100.0 * inputs["part"] / inputs["whole"]}


def symbolic():
    import sympy as sp
    part, whole = sp.symbols("part whole", positive=True)
    return {"pct": 100 * part / whole}
