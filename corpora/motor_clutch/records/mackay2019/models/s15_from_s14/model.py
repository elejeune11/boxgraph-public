import math


def run(inputs, settings):
    t0, fh, c, d = inputs["tau0"], inputs["fhat"], inputs["c"], inputs["d"]
    big = d * math.exp(fh * (c + d))
    den = t0 * (big + c)
    # 1/<tau> = [d e^{fh(c+d)}/den] e^{-c f} + [c/den] e^{d f}
    return {"p_dec": big / den, "p_grow": c / den}
