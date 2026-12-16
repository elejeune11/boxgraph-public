# The x-clamp solution of the BVP equations exactly as printed on p. 461, for t > 0 (the
# delta-function "capacitive surge" at t = 0 is not drawn in Fig. 11 and is left out):
#   y = (a - x2)(1 - exp(-bt/c))/b,   z = -x2 + x2^3/3 - y.
# The printed y starts from 0, not from the resting y1 (see question q_xclamp_y).
import math


def run(inputs, settings):
    a, b, c, x2 = inputs["a"], inputs["b"], inputs["c"], inputs["x2"]
    ts = list(inputs["grid"]["x"])
    zs = []
    for t in ts:
        y = (a - x2) * (1.0 - math.exp(-b * t / c)) / b
        zs.append(-x2 + x2 ** 3 / 3.0 - y)
    return {"z": {"x": ts, "y": zs}}
