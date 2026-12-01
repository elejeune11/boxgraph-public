# Rupture-force density of the two-pathway bond under f(t) = f0 + r t (Eq. 4 with time-dependent rates).
# Bonds intact at the jump: P(f0) = 1 (none taken to break during the jump itself).
# Survival P(f) = exp(-H(f)), H(f) = sum_j k0_j kT/(x_j r) [exp(x_j f/kT) - exp(x_j f0/kT)] (exact);
# density p(f) = k(f)/r P(f), evaluated on a grid of step df from f0 to f_top.
# Output: the force of the highest-force local maximum of p(f) (refined by a parabola through three points);
# if p(f) has no interior maximum, the force of its global maximum.
import math

KB = 1.380649e-2  # pN nm / K


def run(inputs, settings):
    kT = KB * inputs["T"]
    r, f0 = inputs["r"], inputs["f0"]
    pw = [(inputs["k1c"], 0.1 * inputs["x1c"]), (inputs["k1s"], 0.1 * inputs["x1s"])]
    df = float(settings.get("df", 0.01))
    n = int(round((float(settings.get("f_top", 400.0)) - f0) / df)) + 1
    p = []
    for i in range(n):
        f = f0 + i * df
        k = sum(k0 * math.exp(x * f / kT) for k0, x in pw)
        H = sum(k0 * kT / (x * r) * (math.exp(x * f / kT) - math.exp(x * f0 / kT)) for k0, x in pw)
        p.append(k / r * math.exp(-H) if H < 700 else 0.0)
    peak = None
    for i in range(n - 2, 0, -1):
        if p[i] > p[i - 1] and p[i] >= p[i + 1] and p[i] > 0:
            peak = i
            break
    if peak is None:
        return {"fpeak": f0 + df * max(range(n), key=lambda j: p[j])}
    a, b, c = p[peak - 1], p[peak], p[peak + 1]
    den = a - 2 * b + c
    shift = 0.5 * (a - c) / den if den != 0 else 0.0
    return {"fpeak": f0 + (peak + shift) * df}
