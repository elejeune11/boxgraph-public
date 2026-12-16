# Q = cp [ (Tb - Ti)/(Tb - T) - 1 ] Qi + Qi. Temperatures share one reference, so only differences enter.


def run(inputs, settings):
    cp, Tb, Ti, T, Qi = (inputs[k] for k in ("cp", "Tb", "Ti", "T", "Qi"))
    if Tb == T:
        return {"Q": None}
    return {"Q": cp * ((Tb - Ti) / (Tb - T) - 1.0) * Qi + Qi}


def symbolic():
    import sympy as sp
    cp, Tb, Ti, T, Qi = sp.symbols("cp Tb Ti T Qi", positive=True)
    return {"Q": cp * ((Tb - Ti) / (Tb - T) - 1) * Qi + Qi}
