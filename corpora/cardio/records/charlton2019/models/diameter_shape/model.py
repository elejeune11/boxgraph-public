# The 25-yr-old baseline diameter is the unknown prefactor (taken as 1 mm here); the build fits it.


def run(inputs, settings):
    age = inputs["age"]
    m = (inputs["a"] + inputs["b"] * age) / 100.0
    s = (inputs["c"] + inputs["d"] * age) / 100.0
    k = inputs["k"]
    return {"dia": m, "hi": m + k * s, "lo": m - k * s}


def symbolic():
    import sympy as sp
    a, b, c, d, k, age = sp.symbols("a b c d k age")
    m = (a + b * age) / 100
    s = (c + d * age) / 100
    return {"dia": m, "hi": m + k * s, "lo": m - k * s}
