import math


def run(inputs, settings):
    i = inputs
    K, Kon, dl, b = i["Kbind"], i["Kon"], i["delta"], i["b"]
    phi = i["CP"] / i["rho"] - (1 - dl) / Kon
    beta = i["Kin"] * (1 + K) - 1
    C = (1 + K) * i["Kin"] * Kon * i["CI"]
    om = (beta * phi + 1) * Kon
    G = math.sqrt(b * b * (om - beta * dl) ** 2 + 2 * b * C * (beta * dl + om) + C * C)
    return {"A": i["h"] ** 2 * (G - C + b * (beta * phi * Kon - beta * dl - Kon)) / (2 * b * beta * Kon)}
