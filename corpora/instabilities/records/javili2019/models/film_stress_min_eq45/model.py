# Eq. 45 in sigma/E_f against x = k h, minimized numerically over ln x (golden-section, no closed form used).
import math


def _s(x, R, nu):
    return x**2 / 12 + 2 / (R * (3 - nu) * (1 + nu)) / x


def run(inputs, settings):
    R, nu = inputs["Ef_over_Es"], inputs["nu_s"]
    tol = float(settings.get("xatol", 1e-12))
    a, b = math.log(1e-6), math.log(1e6)
    g = (math.sqrt(5) - 1) / 2
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = _s(math.exp(c), R, nu), _s(math.exp(d), R, nu)
    while b - a > tol:
        if fc < fd:
            b, d, fd = d, c, fc
            c = b - g * (b - a)
            fc = _s(math.exp(c), R, nu)
        else:
            a, c, fc = c, d, fd
            d = a + g * (b - a)
            fd = _s(math.exp(d), R, nu)
    x = math.exp((a + b) / 2)
    return {"kcr_h": x, "eps_cr": _s(x, R, nu)}
