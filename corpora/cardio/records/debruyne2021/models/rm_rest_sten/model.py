# Supplement 1c: R = Pd / Qrest,sten; mmHg / (mL/min) -> Wood units is a factor 1000.


def run(inputs, settings):
    return {"R": inputs["Pd_rest"] / inputs["Qrest"] * 1000.0}


def symbolic():
    import sympy as sp
    Pd_rest, Qrest = sp.symbols("Pd_rest Qrest", positive=True)
    return {"R": Pd_rest / Qrest * 1000}
