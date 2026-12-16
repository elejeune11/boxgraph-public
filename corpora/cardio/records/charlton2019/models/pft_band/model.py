def run(inputs, settings):
    m, s, k = inputs["m"], inputs["s"], inputs["k"]
    return {"mean": m, "hi": m + k * s, "lo": m - k * s}


def symbolic():
    import sympy as sp
    m, s, k, age = sp.symbols("m s k age")
    return {"mean": m, "hi": m + k * s, "lo": m - k * s}
