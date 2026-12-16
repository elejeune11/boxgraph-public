# Corrected variant of ../bvp_xclamp: Eq. 2 with x held at x2 and y(0) = y1 gives
#   y = y1 exp(-bt/c) + (a - x2)(1 - exp(-bt/c))/b,   z = -x2 + x2^3/3 - y   (t > 0).
import math


def run(inputs, settings):
    a, b, c, x2, y1 = inputs["a"], inputs["b"], inputs["c"], inputs["x2"], inputs["y1"]
    ts = list(inputs["grid"]["x"])
    zs = []
    for t in ts:
        e = math.exp(-b * t / c)
        y = y1 * e + (a - x2) * (1.0 - e) / b
        zs.append(-x2 + x2 ** 3 / 3.0 - y)
    return {"z": {"x": ts, "y": zs}}
