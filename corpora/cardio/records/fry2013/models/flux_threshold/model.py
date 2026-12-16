# Threshold half way to the first reported step.


def run(inputs, settings):
    return {"F": inputs["step"] / 2.0}


def symbolic():
    import sympy as sp
    step = sp.symbols("step", positive=True)
    return {"F": step / 2}
