# Average the printed surface displacement field (SI p. 4) over the disc r < R, for a unit force, with R = E = 1.
# kc/(pi R E) = |F| / (|d| pi R E). Midpoint quadrature in polar coordinates: n points in r and n in angle.
import math


def _u(x, y, F, nu, R=1.0, E=1.0):
    Fx, Fy, Fz = F
    pre = (1.0 + nu) / (2.0 * math.pi * E) / R
    q = (1.0 - nu) * (4.0 * R**2 - x**2 - y**2) / R**2
    ux = pre * (-(1.0 - 2.0 * nu) * x / R * Fz + q * Fx
                + nu / (4.0 * R**2) * ((8.0 * R**2 - x**2 - 3.0 * y**2) * Fx + 2.0 * x * y * Fy))
    uy = pre * (-(1.0 - 2.0 * nu) * y / R * Fz + q * Fy
                + nu / (4.0 * R**2) * ((8.0 * R**2 - 3.0 * x**2 - y**2) * Fy + 2.0 * x * y * Fx))
    uz = pre * (q * Fz + (1.0 - 2.0 * nu) / R * (x * Fx + y * Fy))
    return ux, uy, uz


def run(inputs, settings):
    nu = inputs["nu"]
    n = int(settings.get("n", 200))
    F = (0.0, 0.0, 1.0) if settings.get("direction", "z") == "z" else (1.0, 0.0, 0.0)
    R = 1.0
    sx = sy = sz = 0.0
    area = 0.0
    dr, dt = R / n, 2.0 * math.pi / n
    for i in range(n):
        r = (i + 0.5) * dr
        for j in range(n):
            t = (j + 0.5) * dt
            w = r * dr * dt
            ux, uy, uz = _u(r * math.cos(t), r * math.sin(t), F, nu)
            sx += ux * w
            sy += uy * w
            sz += uz * w
            area += w
    d = math.sqrt(sx**2 + sy**2 + sz**2) / area
    return {"kc_coef": 1.0 / (d * math.pi * R * 1.0)}
