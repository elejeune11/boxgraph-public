def run(inputs, settings):
    return {"gd_est": inputs["a"] * inputs["gd_true"] + inputs["b"]}


def symbolic():
    import sympy as sp
    a, b, g = sp.symbols("a b gd_true", real=True)
    return {"gd_est": a * g + b}
