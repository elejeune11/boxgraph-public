# Eq. 11 as printed (p. 4). Forces in pN, stiffnesses in pN/nm.


def run(inputs, settings):
    f0, ka, keff, kN, beta = (inputs[k] for k in ("f0", "ka", "keff", "kN", "beta"))
    return {"fa": f0 / (1.0 - beta + (ka / keff + ka / kN))}


def symbolic():
    import sympy as sp
    f0, ka, keff, kN, beta = sp.symbols("f0 ka keff kN beta", positive=True)
    return {"fa": f0 / (1 - beta + (ka / keff + ka / kN))}
