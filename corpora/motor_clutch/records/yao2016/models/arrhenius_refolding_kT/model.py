# Refolding rate by the Arrhenius law of the Methods (p. 10), with the exponent divided by kBT:
#   kf(F) = kf0 exp( int_0^F dxf(F') dF' / kBT ),  dxf = x_TS(F) - x_unfolded(F)
#   x_TS(F) = L0 (coth(F L0 / kBT) - kBT / (F L0))            (rigid body of size L0, as printed)
#   x_unfolded(F): worm-like chain, Marko-Siggia, persistence A, contour Lc
# Units: F, kT in pN and pN*nm; lengths in nm; rates in 1/s.
import math


def _ms_force(x, Lc, A, kT):
    """Marko-Siggia force at extension x (nm)."""
    r = x / Lc
    return (kT / A) * (r + 0.25 / (1.0 - r) ** 2 - 0.25)


def _ms_extension(F, Lc, A, kT):
    """Inverse of the Marko-Siggia law by bisection."""
    if F <= 0:
        return 0.0
    lo, hi = 0.0, Lc * (1 - 1e-12)
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if _ms_force(mid, Lc, A, kT) < F:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def wlc_work(F, Lc, A, kT):
    """int_0^F x_unfolded(f) df = F x(F) - int_0^x(F) f(x) dx (integration by parts, closed form)."""
    x = _ms_extension(F, Lc, A, kT)
    r = x / Lc
    energy = (kT / A) * (x * r / 2.0 + Lc / (4.0 * (1.0 - r)) - Lc / 4.0 - x / 4.0)
    return F * x - energy


def rigid_work(F, L0, kT):
    """int_0^F L0 (coth(f L0/kT) - kT/(f L0)) df = kT ln( sinh(u)/u ), u = F L0 / kT."""
    u = F * L0 / kT
    if u < 1e-6:
        return kT * u * u / 6.0
    # ln sinh(u) = u + ln(1 - exp(-2u)) - ln 2, stable for large u
    return kT * (u + math.log1p(-math.exp(-2.0 * u)) - math.log(2.0) - math.log(u))


def exponent_integral(F, L0, Lc, A, kT):
    """int_0^F dxf(F') dF' in pN*nm."""
    return rigid_work(F, L0, kT) - wlc_work(F, Lc, A, kT)


def run(inputs, settings):
    kT = inputs["kT"]
    I = exponent_integral(inputs["F"], inputs["L0"], inputs["Lc"], inputs["A"], kT)
    return {"kf": inputs["kf0"] * math.exp(I / kT)}
