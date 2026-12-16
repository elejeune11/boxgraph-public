# The boundary input of the boundary-value problem (23), as printed in Eq. (24):
#   F(t) = (z0/2)(1 - cos(2 pi t/t0)),  t0 >= t >= 0
#        = 0,                           t >= t0
# It is the curve labelled x = 0 in Figs. 8-10.
import math


def run(inputs, settings):
    t0, z0, t = float(inputs["t0"]), float(inputs["z0"]), float(inputs["t"])
    if 0.0 <= t <= t0:
        return {"z": 0.5 * z0 * (1.0 - math.cos(2.0 * math.pi * t / t0))}
    return {"z": 0.0}
