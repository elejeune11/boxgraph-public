import math


def run(inputs, settings):
    V = inputs["V"]
    K1 = inputs["K10"] * math.exp(V / inputs["s1"])
    K2 = inputs["K20"] * math.exp(V / inputs["s2"])
    a = K1 * K2                       # weight of A relative to R1 in one subunit
    total = (1.0 + K1 + a) ** 4       # all 4-subunit configurations, independent subunits
    o = inputs["theta"] * a**4        # O (all A) stabilized by theta: its closing rate is 4 delta / theta
    return {"Po": o / (total - a**4 + o)}   # maximum (K1, K2 -> infinity) is 1
