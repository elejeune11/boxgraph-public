# Eqs. S6-S9, one period from y0 = -dg/2 - dp to y0 + 2 dg + 2 dp, repeated periodically.
import math


def run(inputs, settings):
    y, dg, dp = inputs["y"], inputs["dg"], inputs["dp"]
    ks0, ks1 = inputs["ks_soft"], inputs["ks_stiff"]
    y0 = -0.5 * dg - dp
    L = 2 * dg + 2 * dp
    y = y0 + (y - y0) % L
    if y == y0:
        y += L
    if y <= -0.5 * dg:
        ks = ks0                                                              # S6
    elif y <= 0.5 * dg:
        ks = ks0 + 0.5 * (1 + math.erf(4 * y / dg)) * (ks1 - ks0)             # S7
    elif y <= 0.5 * dg + dp:
        ks = ks1                                                              # S8
    else:
        ks = ks1 + 0.5 * (1 + math.erf(4 * (y - dg - dp) / dg)) * (ks0 - ks1)  # S9
    return {"ks": ks}
