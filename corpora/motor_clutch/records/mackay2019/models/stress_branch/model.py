import math


def _tau(i, f):
    return 1.0 / (i["p_dec"] * math.exp(-i["c"] * f) + i["p_grow"] * math.exp(i["d"] * f))


def _state(i, f):
    """Clustered steady state of Eqs. 1a-1c (n = 1) at force f per bound integrin.

    Kbind(f) = kbind <tau(f)> (Eq. S16) with kbind = Kbind0/<tau(0)>. The area solves Eq. 1a = 0
    with the Min-nullsurface (Eq. S9) and Lin = Kbind Min (Eq. S8); the larger root is the elevated branch."""
    K = i["Kbind0"] * _tau(i, f) / _tau(i, 0.0)
    beta = i["Kin"] * (1 + K) - 1
    C = (1 + K) * i["Kin"] * i["Kon"] * i["CI"]
    b, dl, Kon, phi = i["b"], i["delta"], i["Kon"], i["phi"]
    qa = b * beta * Kon
    qb = b * Kon + C + dl * b * beta - phi * b * beta * Kon
    qc = -(phi * b * Kon + phi * C - dl * b)
    disc = qb * qb - 4 * qa * qc
    if disc < 0:
        return None
    a = (-qb + math.sqrt(disc)) / (2 * qa)
    if a <= 0:
        return None
    h2 = i["h"] ** 2
    A = a * h2
    M = A * i["CI"] * i["Kin"] * h2 / (A * beta + h2)     # Eq. S9
    L = K * M                                             # Eq. S8
    return A, f * L / A                                   # area (um^2), stress (pN/um^2 = Pa), Eq. S17


def _sigma(i, f):
    s = _state(i, f)
    return -1.0 if s is None else s[1]


def _critical(i, settings):
    """sigma_c: the largest stress on the elevated branch (the saddle node), found on a grid of f
    and refined by golden-section search."""
    fmax, n = settings.get("f_max", 120.0), int(settings.get("n_grid", 2400))
    fs = [fmax * (k + 1) / n for k in range(n)]
    ss = [_sigma(i, f) for f in fs]
    k = max(range(n), key=lambda j: ss[j])
    lo, hi = fs[max(k - 1, 0)], fs[min(k + 1, n - 1)]
    g = (math.sqrt(5) - 1) / 2
    for _ in range(80):
        x1, x2 = hi - g * (hi - lo), lo + g * (hi - lo)
        if _sigma(i, x1) > _sigma(i, x2):
            hi = x2
        else:
            lo = x1
    fc = 0.5 * (lo + hi)
    return fc, _sigma(i, fc)


def run(inputs, settings):
    target = inputs["sigma"] * 1000.0
    fc, sc = _critical(inputs, settings)
    if target > sc:
        return {"A": float("nan")}
    if target <= 0:
        s = _state(inputs, 0.0)
        return {"A": s[0] if s else float("nan")}
    lo, hi = 0.0, fc            # sigma rises from 0 to sigma_c on the stable branch
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if _sigma(inputs, mid) < target:
            lo = mid
        else:
            hi = mid
    return {"A": _state(inputs, 0.5 * (lo + hi))[0]}
