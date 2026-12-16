def run(inputs, settings):
    age = inputs["age"]
    m = inputs["a"] + inputs["b"] * age
    s = inputs["c"] + inputs["d"] * age
    k = inputs["k"]
    return {"pvc": m, "hi": m + k * s, "lo": m - k * s}


def symbolic():
    import sympy as sp
    a, b, c, d, k, age = sp.symbols("a b c d k age")
    m = a + b * age
    s = c + d * age
    return {"pvc": m, "hi": m + k * s, "lo": m - k * s}
