# v = Q/A; Q in ml/min (cm^3/min), A in mm^2 (1 mm^2 = 0.01 cm^2), v in cm/s.


def run(inputs, settings):
    return {"v": (inputs["Q"] / 60.0) / (inputs["A"] * 0.01)}


def symbolic():
    import sympy as sp
    Q, A = sp.symbols("Q A", positive=True)
    return {"v": (Q / 60) / (A / 100)}
