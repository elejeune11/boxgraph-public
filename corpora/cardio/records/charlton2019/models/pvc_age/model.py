def run(inputs, settings):
    return {"pvc": inputs["base"] * (inputs["a"] + inputs["b"] * inputs["age"]) / 100.0}


def symbolic():
    import sympy as sp
    a, b, base, age = sp.symbols("a b base age")
    return {"pvc": base * (a + b * age) / 100}
