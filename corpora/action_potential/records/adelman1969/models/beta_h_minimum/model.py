# Minimum of Eq. 9 over the potentials plotted in Fig. 10: root of its derivative, by bisection to rounding.
import math


def run(inputs, settings):
    K, E1, s1, c = inputs["K"], inputs["E1"], inputs["s1"], inputs["c"]
    B = K / (inputs["p"] * K + inputs["q"])

    def slope(E):
        x = math.exp(-(E + E1) / s1)
        return x / (s1 * (1.0 + x) ** 2) - c * B * math.exp(-E * B)

    lo, hi = float(settings["E_lo_mV"]), float(settings["E_hi_mV"])
    if not (slope(lo) < 0 < slope(hi)):
        raise ValueError("beta_h has no minimum inside the range of Fig. 10")
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if slope(mid) < 0 else (lo, mid)
    return {"E_min": 0.5 * (lo + hi)}
