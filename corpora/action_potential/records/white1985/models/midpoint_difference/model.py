def run(inputs, settings):
    return {"dV": inputs["V_f"] - inputs["V_Q"]}


def symbolic():
    import sympy as sp
    a, b = sp.symbols("V_f V_Q", real=True)
    return {"dV": a - b}
