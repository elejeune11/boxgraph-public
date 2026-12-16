def run(inputs, settings):
    b, s, k = inputs["bias"], inputs["sd"], inputs["k"]
    return {"lo": b - k * s, "hi": b + k * s}


def symbolic():
    import sympy as sp
    bias, sd, k = sp.symbols("bias sd k", real=True)
    return {"lo": bias - k * sd, "hi": bias + k * sd}
