KB_PN_NM_PER_K = 1.380649e-2  # Boltzmann constant in pN nm / K


def relative_extension(f_reduced):
    """As coil_extension_ms: z = x/L solving f = 1/(4(1-z)^2) - 1/4 + z, by bisection."""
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
    x = relative_extension(inputs["F"] * inputs["A"] / kT) * L
    return {"step": x - inputs["Lh"]}
