def run(inputs, settings):
    # mmHg / (mL/min) -> mmHg min/mL
    return {"TMR": inputs["Pd"] / inputs["Q"]}


def symbolic():
    import sympy as sp
    Pd, Q = sp.symbols("Pd Q", positive=True)
    return {"TMR": Pd / Q}
