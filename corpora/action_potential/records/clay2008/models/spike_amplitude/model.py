# Spike amplitude A = V_peak - V_rest (mV).


def run(inputs, settings):
    return {"A": inputs["V_peak"] - inputs["V_rest"]}


def symbolic():
    import sympy as sp
    V_peak, V_rest = sp.symbols("V_peak V_rest", real=True)
    return {"A": V_peak - V_rest}
