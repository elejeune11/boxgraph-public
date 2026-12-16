import math


def run(inputs, settings):
    return {"pairs": float(math.comb(int(round(inputs["n"])), int(round(inputs["k"]))))}
