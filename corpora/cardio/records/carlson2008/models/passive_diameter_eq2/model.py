# Passive vessel: wall tension from the law of Laplace, T = P D / 2, balanced by the
# passive tension of Eq. 2, Tpass = Cpass exp[C'pass (D/D0 - 1)] (activation A = 0).
# Units: P in mmHg, D and D0 in um, Cpass in dyn/cm. 1 mmHg = 1333.224 dyn/cm^2; 1 um = 1e-4 cm.
import math

MMHG = 1333.224


def _f(D, P, Cpass, Cpass1, D0):
    return P * MMHG * D * 1e-4 / 2.0 - Cpass * math.exp(min(Cpass1 * (D / D0 - 1.0), 60.0))


def run(inputs, settings):
    P, Cpass, Cpass1, D0 = inputs["P"], inputs["Cpass"], inputs["Cpass1"], inputs["D0"]
    # f > 0 at small D (Laplace tension exceeds passive) and f < 0 at large D (the
    # exponential wins): the stable equilibrium is the largest sign change from + to -
    n = 4000
    grid = [D0 * (0.01 + 3.0 * i / n) for i in range(n + 1)]
    vals = [_f(D, P, Cpass, Cpass1, D0) for D in grid]
    root = None
    for i in range(n):
        if vals[i] > 0 >= vals[i + 1]:
            a, b = grid[i], grid[i + 1]
            for _ in range(80):
                mid = 0.5 * (a + b)
                if _f(mid, P, Cpass, Cpass1, D0) > 0:
                    a = mid
                else:
                    b = mid
            root = 0.5 * (a + b)
    if root is None:
        raise ValueError("no passive equilibrium diameter")
    return {"D": root}
