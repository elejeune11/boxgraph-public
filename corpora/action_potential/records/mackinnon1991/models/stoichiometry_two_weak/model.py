"""The p. 4 alternative in words: species with n and n-1 mutant subunits both have the
mutant's unblocked fraction U_mut, every other hybrid is blocked (R = 0). Then
U_mix/U_mut = F_n + F_(n-1) = f_mut^n + n f_mut^(n-1) f_wt, with f_wt = 1 - f_mut.
Solved for n as a real number by bisection (the left side falls with n for n >= 1).
"""


def _g(n, f):
    return f**n + n * f ** (n - 1) * (1.0 - f)


def run(inputs, settings):
    f = inputs["fmut"]
    r = inputs["Umix"] / inputs["Umut"]
    lo, hi = 1.0, 1000.0
    if not (_g(hi, f) < r < _g(lo, f)):
        raise ValueError("ratio U_mix/U_mut outside the range this relation can give")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _g(mid, f) > r:
            lo = mid
        else:
            hi = mid
    return {"n": 0.5 * (lo + hi)}
