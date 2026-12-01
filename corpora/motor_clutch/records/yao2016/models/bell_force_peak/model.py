# Most probable unfolding force of one domain group under a constant loading rate r: the
# maximum of the printed unfolding force probability density (Methods, p. 10)
#   rho(F) = (ku0/r) exp{ dxu F/kBT + kBT ku0/(dxu r) [1 - exp(dxu F/kBT)] }
# found numerically on a fine force grid, then refined by golden-section search.
# Units: F in pN, r in pN/s, dxu in nm, kT in pN*nm, ku0 in 1/s.
import math


def log_density(F, ku0, dxu, r, kT):
    a = dxu / kT
    return math.log(ku0 / r) + a * F + (ku0 / (a * r)) * (1.0 - math.exp(a * F))


def run(inputs, settings):
    ku0, dxu, r, kT = inputs["ku0"], inputs["dxu"], inputs["r"], inputs["kT"]
    fmax = settings.get("F_max", 100.0)
    n = int(settings.get("n_grid", 20000))
    best, fbest = -math.inf, 0.0
    for i in range(n + 1):
        F = fmax * i / n
        v = log_density(F, ku0, dxu, r, kT)
        if v > best:
            best, fbest = v, F
    lo, hi = max(0.0, fbest - fmax / n), min(fmax, fbest + fmax / n)
    g = (math.sqrt(5) - 1) / 2
    for _ in range(100):
        c, d = hi - g * (hi - lo), lo + g * (hi - lo)
        if log_density(c, ku0, dxu, r, kT) > log_density(d, ku0, dxu, r, kT):
            hi = d
        else:
            lo = c
    return {"F_peak": 0.5 * (lo + hi)}
