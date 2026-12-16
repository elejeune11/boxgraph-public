# A rate constant measured at T, referred to Tref with a temperature coefficient Q10.


def run(inputs, settings):
    return {"b_ref": inputs["b"] * inputs["Q10"] ** ((inputs["Tref"] - inputs["T"]) / 10.0)}


def symbolic():
    import sympy as sp
    b, Q10 = sp.symbols("b Q10", positive=True)
    T, Tref = sp.symbols("T Tref", real=True)
    return {"b_ref": b * Q10 ** ((Tref - T) / 10)}
