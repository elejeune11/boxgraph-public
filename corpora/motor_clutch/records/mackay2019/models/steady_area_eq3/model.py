import math


def _parts(i):
    beta = i["Kin"] * (1 + i["Kbind"]) - 1
    C = (1 + i["Kbind"]) * i["Kin"] * i["Kon"] * i["CI"]
    om = (beta * i["phi"] + 1) * i["Kon"]
    b, dl = i["b"], i["delta"]
    G = math.sqrt(b * b * (om - beta * dl) ** 2 + 2 * b * C * (beta * dl + om) + C * C)
    return beta, C, G


def run(inputs, settings):
    i = inputs
    beta, C, G = _parts(i)
    return {"A": i["h"] ** 2 * (G - C + i["b"] * beta * (i["phi"] * i["Kon"] - i["delta"])) / (2 * i["b"] * beta * i["Kon"])}
