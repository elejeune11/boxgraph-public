# The relative spread of the threshold scales as 1/sqrt(N) (p. 82): R_axon = R_node sqrt(N_node/N_axon). In percent.
import math


def run(inputs, settings):
    return {"R": inputs["R_node"] * math.sqrt(inputs["N_node"] / inputs["N_axon"])}


def symbolic():
    import sympy as sp
    R, a, b = sp.symbols("R_node N_node N_axon", positive=True)
    return {"R": R * sp.sqrt(a / b)}
