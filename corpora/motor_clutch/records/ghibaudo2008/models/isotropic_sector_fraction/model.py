def run(inputs, settings):
    return {"f": 100.0 * inputs["w"] / inputs["range"]}


def symbolic():
    import sympy as sp
    w, rng = sp.symbols("w range", positive=True)
    return {"f": 100 * w / rng}
