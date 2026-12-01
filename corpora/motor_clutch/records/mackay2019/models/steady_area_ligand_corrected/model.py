import math


def run(inputs, settings):
    i = inputs
    K = i["ratio"] * i["L"]
    beta = i["Kin"] * (1 + K) - 1
    C = (1 + K) * i["Kin"] * i["Kon"] * i["CI"]
    om = (beta * i["phi"] + 1) * i["Kon"]
    b, dl, Kon = i["b"], i["delta"], i["Kon"]
    G = math.sqrt(b * b * (om - beta * dl) ** 2 + 2 * b * C * (beta * dl + om) + C * C)
    return {"A": i["h"] ** 2 * (G - C + b * (beta * i["phi"] * Kon - beta * dl - Kon)) / (2 * b * beta * Kon)}
