# Half point of h_oo normalised to its largest value in the same solution, on a grid of potentials from
# -140 mV (the most negative prepulse of the text) upward, with linear interpolation. Eq. 5 with (E + Ec), Ec = 80.
import math


def h_inf(E, i):
    K = i["K"]
    u = (E + i["Ec"]) / i["s"]
    a = i["A0"] * math.exp(-i["kA"] * K) * i["s"] * (1.0 if abs(u) < 1e-12 else u / math.expm1(u))
    B = K / (i["p"] * K + i["q"])
    b = 1.0 / (math.exp(-(E + i["E1"]) / i["s1"]) + 1.0) + i["c"] * math.exp(-E * B)
    return a / (a + b)


def run(inputs, settings):
    lo, hi, dE = settings["E_lo_mV"], settings["E_hi_mV"], settings["dE_mV"]
    n = int(round((hi - lo) / dE))
    E = [lo + k * dE for k in range(n + 1)]
    h = [h_inf(e, inputs) for e in E]
    top = max(range(n + 1), key=lambda k: h[k])
    half = 0.5 * h[top]
    for k in range(top, n):
        if h[k] >= half > h[k + 1]:
            return {"E_half": E[k] + dE * (h[k] - half) / (h[k] - h[k + 1])}
    raise ValueError("h_oo does not fall to half its largest value in the range")
