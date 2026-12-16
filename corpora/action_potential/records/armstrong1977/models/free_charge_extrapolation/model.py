# Immobilized charge proportional to the fraction of channels inactivated; extrapolate to all channels.


def run(inputs, settings):
    return {"free": 1.0 - (1.0 - inputs["Q_min"]) / (1.0 - inputs["I_min"])}


def symbolic():
    import sympy as sp
    Q_min, I_min = sp.symbols("Q_min I_min", positive=True)
    return {"free": 1 - (1 - Q_min) / (1 - I_min)}
