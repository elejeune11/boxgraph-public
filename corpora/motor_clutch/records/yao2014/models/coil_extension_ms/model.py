KB_PN_NM_PER_K = 1.380649e-2  # Boltzmann constant in pN nm / K


def relative_extension(f_reduced):
    """z = x/L solving f = 1/(4(1-z)^2) - 1/4 + z for f >= 0, by bisection (the right side rises in z)."""
    lo, hi = 0.0, 1.0 - 1e-12
    for _ in range(200):
        z = 0.5 * (lo + hi)
        g = 0.25 / (1.0 - z) ** 2 - 0.25 + z
        if g < f_reduced:
            lo = z
        else:
            hi = z
    return 0.5 * (lo + hi)


def run(inputs, settings):
    kT = KB_PN_NM_PER_K * inputs["T"]
    L = inputs["n"] * inputs["b"]
    z = relative_extension(inputs["F"] * inputs["A"] / kT)
    return {"x": z * L}
