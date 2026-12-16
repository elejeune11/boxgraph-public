def run(inputs, settings):
    return {"factor": inputs["err_C"] / inputs["err_gamma"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("err_C err_gamma", positive=True)
    return {"factor": a / b}
