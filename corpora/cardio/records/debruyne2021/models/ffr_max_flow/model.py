def run(inputs, settings):
    return {"Qmax": inputs["FFR"] * inputs["Qmax_N"]}


def symbolic():
    import sympy as sp
    FFR, Qmax_N = sp.symbols("FFR Qmax_N", positive=True)
    return {"Qmax": FFR * Qmax_N}
