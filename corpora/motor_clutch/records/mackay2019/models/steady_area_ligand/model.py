import math


def run(inputs, settings):
    i = inputs
    K = i["ratio"] * i["L"]
    beta = i["Kin"] * (1 + K) - 1
    C = (1 + K) * i["Kin"] * i["Kon"] * i["CI"]
    om = (beta * i["phi"] + 1) * i["Kon"]
    b, dl = i["b"], i["delta"]
    G = math.sqrt(b * b * (om - beta * dl) ** 2 + 2 * b * C * (beta * dl + om) + C * C)
    return {"A": i["h"] ** 2 * (G - C + b * beta * (i["phi"] * i["Kon"] - dl)) / (2 * b * beta * i["Kon"])}
