# Mean and SD of a distribution given as probability per bin at evenly spaced radii (um). The bin
# width cancels: only the shape matters. Points without a value are left out by the build.
import math


def run(inputs, settings):
    r, p = inputs["P"]["x"], inputs["P"]["y"]
    w = [max(v, 0.0) for v in p]
    s = sum(w)
    m = sum(a * b for a, b in zip(r, w)) / s
    var = sum(b * (a - m) ** 2 for a, b in zip(r, w)) / s
    return {"mean": m, "sd": math.sqrt(var)}
