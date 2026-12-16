import math


def run(inputs, settings):
    K = inputs["K0"] * math.exp(inputs["V"] / inputs["s"])
    L = inputs["L"]
    w = [1.0, 4 * K, 6 * K**2, 4 * K**3, K**4, L * K**4]
    return {"Po": (w[5] / sum(w)) / (L / (1.0 + L))}
