# Eqs. 7-8 (SI p. 11-12). Units: pN * nm / (nm/s * s * nm^2) = pN/nm^2 = 1e6 Pa.
PN_PER_NM2_IN_PA = 1e6


def run(inputs, settings):
    Fm, F_AC, vmax, L, A, dt = (inputs[k] for k in ("Fm", "F_AC", "vmax", "L", "A", "dt"))
    E = Fm * L / (vmax * dt * A)                      # Eq. 7, pN/nm^2
    v = (Fm - F_AC) * L / (E * A * dt)                # Eq. 8, nm/s
    return {"E": E * PN_PER_NM2_IN_PA, "v": v}


def symbolic():
    import sympy as sp
    Fm, F_AC, vmax, L, A, dt = sp.symbols("Fm F_AC vmax L A dt", positive=True)
    E = Fm * L / (vmax * dt * A)
    return {"E": E * PN_PER_NM2_IN_PA, "v": sp.simplify((Fm - F_AC) * L / (E * A * dt))}
