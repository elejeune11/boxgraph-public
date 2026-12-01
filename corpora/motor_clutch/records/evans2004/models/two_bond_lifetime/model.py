import math


def _k(i, f):
    w = math.exp((f - i["fcross"]) / i["f12"])
    return (i["k1"] + i["inv_toff"] * math.exp(f / i["fbeta"]) * w) / (w + 1.0)


def run(inputs, settings):
    f = inputs["f"]
    kf, kh = _k(inputs, f), _k(inputs, f / 2.0)
    return {"t2": (kf + 2.0 * kh) / (2.0 * kf * kh)}
