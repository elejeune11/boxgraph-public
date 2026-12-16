# Bland-Altman statistics of the differences read from Fig. 2B (y), one point per artery as read.
import math


def run(inputs, settings):
    y = inputs["D"]["y"]
    n = len(y)
    d = sum(y) / n
    sd = math.sqrt(sum((v - d) ** 2 for v in y) / (n - 1))
    return {"d": d, "ULA": d + inputs["k"] * sd, "LLA": d - inputs["k"] * sd}
