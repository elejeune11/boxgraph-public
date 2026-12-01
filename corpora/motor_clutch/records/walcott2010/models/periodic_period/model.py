# Constant density N/P^2 in a square periodic domain: P1 = sqrt(N1 * P0^2 / N0), periods in units of L.
import math


def run(inputs, settings):
    return {"P1": math.sqrt(inputs["N1"] * inputs["P0"] ** 2 / inputs["N0"])}


def symbolic():
    import sympy as sp
    P0, N0, N1 = sp.symbols("P0 N0 N1", positive=True)
    return {"P1": sp.sqrt(N1 * P0**2 / N0)}
