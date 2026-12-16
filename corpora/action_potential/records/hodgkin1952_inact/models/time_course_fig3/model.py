import math


def run(inputs, settings):
    # Fig. 3: y = y_inf - (y_inf - 1) exp(-t/tau), y_inf = h(V1)/h(0); t and tau in ms
    y_inf = inputs["h1"] / inputs["h0"]
    return {"y": y_inf - (y_inf - 1.0) * math.exp(-inputs["t"] / inputs["tau"])}


def symbolic():
    import sympy as sp
    h1, h0, tau, t = sp.symbols("h1 h0 tau t", positive=True)
    y_inf = h1 / h0
    return {"y": y_inf - (y_inf - 1) * sp.exp(-t / tau)}
