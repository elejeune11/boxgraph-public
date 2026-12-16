import math

from scipy import stats


def run(inputs, settings):
    p1 = inputs["p1"] / 100.0
    p2 = p1 * (1 - inputs["rel"] / 100.0)
    za = stats.norm.ppf(1 - inputs["alpha"] / 200.0)
    zb = stats.norm.ppf(inputs["power"] / 100.0)
    r = inputs["r"]
    n1 = (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2) / r) / (p1 - p2) ** 2
    n1 = math.ceil(n1 - 1e-9)
    return {"N": float(n1 + math.ceil(r * n1 - 1e-9))}
