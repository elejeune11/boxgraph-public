def run(inputs, settings):
    return {"share": 100.0 * inputs["count"] / inputs["total"]}


def symbolic():
    import sympy as sp
    count, total = sp.symbols("count total", positive=True)
    return {"share": 100 * count / total}
