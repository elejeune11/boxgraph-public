def run(inputs, settings):
    return {"length": inputs["base"] * (inputs["a"] + inputs["b"] * inputs["age"]) / 100.0}


def symbolic():
    import sympy as sp
    a, b, base, age = sp.symbols("a b base age")
    return {"length": base * (a + b * age) / 100}
