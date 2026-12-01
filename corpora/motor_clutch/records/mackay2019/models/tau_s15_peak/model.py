import math


def run(inputs, settings):
    p1, c, p2, d = inputs["p_dec"], inputs["c"], inputs["p_grow"], inputs["d"]
    f = math.log(p1 * c / (p2 * d)) / (c + d)
    return {"f_peak": f, "tau_peak": 1.0 / (p1 * math.exp(-c * f) + p2 * math.exp(d * f))}
