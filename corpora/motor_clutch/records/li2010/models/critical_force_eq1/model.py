# The force at which ku of Eq. 1 is smallest (lifetime largest): the catch-to-slip crossover ("critical force",
# p. 3: the lifetime of a catch bond grows with applied force until a critical value). Eq. 1 has no closed-form
# minimum, so it is found by a scan and a golden-section refinement.
import math


def _ku(i, f):
    a = i["Phi"] * math.exp(-i["gamma12"] * f)  # Eq. 1 divided through by e^(gamma12 f)
    return (a * i["k1"] * math.exp(-i["gamma1"] * f) + i["k2"] * math.exp(i["gamma2"] * f)) / (a + 1.0)


def run(inputs, settings):
    f_max, n = float(settings["f_max"]), int(settings["n"])
    step = f_max / (n - 1)
    j = min(range(n), key=lambda k: _ku(inputs, k * step))
    lo, hi = max(0.0, (j - 1) * step), min(f_max, (j + 1) * step)
    g = (math.sqrt(5) - 1) / 2
    for _ in range(100):
        a, b = hi - g * (hi - lo), lo + g * (hi - lo)
        if _ku(inputs, a) < _ku(inputs, b):
            hi = b
        else:
            lo = a
    return {"f_c": 0.5 * (lo + hi)}
