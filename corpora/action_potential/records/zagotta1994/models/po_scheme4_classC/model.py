import math


def run(inputs, settings):
    K = inputs["K0"] * math.exp(inputs["V"] / inputs["s"])
    L, f = inputs["L"], inputs["f"]
    closed = [math.comb(4, i) * K**i for i in range(5)]
    # Scheme IV labels only C5 <-> O5 with L; the O row's 4Kf, 3/2Kf, ... make Ci <-> Oi equal L f^(i-5)
    opened = [closed[i] * L * f ** (i - 4) for i in range(5)]
    po = sum(opened) / (sum(closed) + sum(opened))
    return {"Po": po / (L / (1.0 + L))}   # maximum as K -> infinity: L/(1+L)
