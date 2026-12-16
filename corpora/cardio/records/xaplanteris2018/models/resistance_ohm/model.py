# R = Pd / Q; mmHg / (mL/min) -> mmHg/(L/min) is a factor 1000.


def run(inputs, settings):
    if inputs["Q"] == 0:
        return {"R": None}
    return {"R": inputs["Pd"] / inputs["Q"] * 1000.0}


def symbolic():
    import sympy as sp
    Pd, Q = sp.symbols("Pd Q", positive=True)
    return {"R": Pd / Q * 1000}
