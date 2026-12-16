# Q = 1.08 (Ti/T) Qi - 0.08 Qi, the constants as printed.


def run(inputs, settings):
    Ti, T, Qi = inputs["Ti"], inputs["T"], inputs["Qi"]
    if T == 0:
        return {"Q": None}
    return {"Q": 1.08 * (Ti / T) * Qi - 0.08 * Qi}


def symbolic():
    import sympy as sp
    Ti, T, Qi = sp.symbols("Ti T Qi", positive=True)
    return {"Q": sp.Rational(108, 100) * (Ti / T) * Qi - sp.Rational(8, 100) * Qi}
