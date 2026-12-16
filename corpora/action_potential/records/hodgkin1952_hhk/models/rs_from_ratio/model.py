def run(inputs, settings):
    return {"rs": inputs["ratio"] * inputs["rcd"]}


def symbolic():
    import sympy as sp
    ratio, rcd = sp.symbols("ratio rcd", positive=True)
    return {"rs": ratio * rcd}
