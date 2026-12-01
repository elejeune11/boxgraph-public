"""Eq. 4 (half-space, Poisson ratio 1/2) summed over a disc of uniform shear stress P along x.

The x component of P + (n.P) n is P (1 + cos^2 phi); with dS = rho drho dphi the 1/rho of Eq. 4
cancels the rho of dS. The integral is done by the midpoint rule (settings n_r, n_phi).
kPa * um / kPa = um.
"""
import math


def run(inputs, settings):
    P, a, E = inputs["P"], inputs["a"], inputs["E"]
    nr, nphi = int(settings.get("n_r", 200)), int(settings.get("n_phi", 720))
    dr, dphi = a / nr, 2 * math.pi / nphi
    total = 0.0
    for i in range(nr):
        rho = (i + 0.5) * dr
        for j in range(nphi):
            phi = (j + 0.5) * dphi
            total += 3.0 / (4 * math.pi * E * rho) * P * (1 + math.cos(phi) ** 2) * rho * dr * dphi
    return {"ux": total}


def symbolic():
    import sympy as sp
    P, a, E, rho, phi = sp.symbols("P a E rho phi", positive=True)
    integrand = 3 / (4 * sp.pi * E * rho) * P * (1 + sp.cos(phi) ** 2) * rho
    return {"ux": sp.simplify(sp.integrate(sp.integrate(integrand, (phi, 0, 2 * sp.pi)), (rho, 0, a)))}
