# A helper model for the relator: the paper states its single-bond rupture rate as the Bell-Evans
# formula, citing refs. 21-23 (bell1978, evans1997); it is a step inside slider_sim and mf_friction,
# which print no rupture rate of their own.
# k_rupt = k- exp(r x).  Ports: kminus 1/s, r 1/nm, x nm -> krupt 1/s.
import math


def run(inputs, settings):
    return {"krupt": inputs["kminus"] * math.exp(inputs["r"] * inputs["x"])}


def symbolic():
    import sympy as sp
    kminus, r, x = sp.symbols("kminus r x", positive=True)
    return {"krupt": kminus * sp.exp(r * x)}
