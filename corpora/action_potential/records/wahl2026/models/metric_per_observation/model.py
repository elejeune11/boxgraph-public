def run(inputs, settings):
    return {"avg": inputs["total"] / inputs["M"]}


def symbolic():
    import sympy as sp
    total, M = sp.symbols("total M", positive=True)
    return {"avg": total / M}
