import math


def run(inputs, settings):
    K = inputs["K0"] * math.exp(inputs["V"] / inputs["s"])
    p = inputs["phi"]
    # Eq. 1: weights are products of the equilibrium constants along the chain
    w = [1.0, 4 * K, 6 * K**2 * p, 4 * K**3 * p**3, K**4 * p**6]
    return {"Po": w[4] / sum(w)}   # the maximum (K -> infinity) is 1
