# A straight line on the semilogarithmic plot of Fig. 12, from its starting point (t_start, y_start).
import math


def run(inputs, settings):
    p = inputs
    return {"y": p["y_start"] * math.exp(-(p["dt"] - p["t_start"]) / p["tau"])}


def symbolic():
    import sympy as sp
    y_start, t_start, tau, dt = sp.symbols("y_start t_start tau dt", positive=True)
    return {"y": y_start * sp.exp(-(dt - t_start) / tau)}
