def run(inputs, settings):
    return {"MPR": inputs["MBF_stress"] / inputs["MBF_rest"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("MBF_stress MBF_rest", positive=True)
    return {"MPR": a / b}
