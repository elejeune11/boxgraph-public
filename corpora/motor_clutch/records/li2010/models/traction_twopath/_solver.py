"""Steady state of the two-layer master equations (Eqs. 5-9, p. 4-5) and the traction stress (Eq. 7).

Units throughout: x, d0, x0 in nm; v0 in nm/s; kr, kl in pN/nm; lam in pN*s/nm; kb0 in 1/s; forces in pN;
rho in molecules/um^2, so rho * pN is pN/um^2.

As printed:
  f(x)        = kr (sqrt(x^2 + d0^2) - d0)                  force on a bound complex (p. 3)
  f_par(x)    = f(x) x / sqrt(x^2 + d0^2)                   its projection on the flow direction ('||', p. 5)
  v1          = v0 kl / (kr + kl)                           drift of bound receptors (p. 3)
  v2_par(x)   = [kr (sqrt(x^2 + d0^2) - d0) / lam] x / sqrt(x^2 + d0^2)   relaxation of unbound ones (p. 4-5)
  kb(x)       = kb0 exp(-(x/x0)^2)                          rebinding (p. 4)
  Pb(x)       = C exp[-(1/v1) int ku(f) dx + int kb/v2_par dx]           Eq. 9
  Pu(x)       = Pb(x) v1 / v2_par(x)                                       Eq. 9
  int_0^inf (Pb + Pu) dx = 1;  F(v0) = rho int f_par Pb dx                Eq. 7

The indefinite integrals in Eq. 9 have no stated lower limit; the constant is absorbed by C. They are
evaluated here by the trapezoid rule on a grid of x, anchored at the first maximum of the exponent so
that the large values of the exponent near x = 0 (where kb/v2_par grows as 1/x^3) do not cost precision.
"""

import numpy as np


def grid(dx, x_max, x_min=1e-4, x_fine=0.05, n_fine=200):
    """Geometric points from x_min to x_fine, then uniform steps of dx to x_max (nm)."""
    g = np.geomspace(x_min, x_fine, n_fine)
    u = np.arange(x_fine + dx, x_max + 0.5 * dx, dx)
    return np.concatenate([g, u])


def solve(v0, ku, kl, kr, d0, lam, x0, kb0, rho, dx, x_max):
    """ku: a function of force (pN, array) giving the unbinding rate (1/s). Returns a dict with the
    traction stress F (pN/um^2), the bound fraction, and the grid x with Pb(x) (1/nm)."""
    x = grid(dx, x_max)
    s = np.sqrt(x * x + d0 * d0)
    stretch = x * x / (s + d0)  # sqrt(x^2+d0^2) - d0 without cancellation
    f = kr * stretch
    f_par = f * x / s
    v1 = v0 * kl / (kr + kl)
    v2 = (kr * stretch / lam) * x / s
    kb = kb0 * np.exp(-(x / x0) ** 2)
    with np.errstate(over="ignore", invalid="ignore", divide="ignore"):
        rate = ku(f)
        dphi = -rate / v1 + kb / v2
    dphi = np.where(np.isnan(dphi), -np.inf, dphi)
    neg = np.nonzero(dphi <= 0)[0]
    i0 = int(neg[0]) if len(neg) else len(x) - 1
    phi = np.empty_like(x)
    phi[i0] = 0.0
    seg = 0.5 * (dphi[1:] + dphi[:-1]) * np.diff(x)
    with np.errstate(invalid="ignore"):
        phi[i0 + 1:] = np.cumsum(seg[i0:])
        phi[:i0] = -np.cumsum(seg[:i0][::-1])[::-1]
    phi = np.where(np.isnan(phi), -np.inf, phi)
    lpb = phi
    lpu = phi + np.log(v1 / v2)
    m = max(np.max(lpb), np.max(lpu))
    pb = np.exp(lpb - m)
    pu = np.exp(lpu - m)
    z = np.trapezoid(pb + pu, x)
    pb = pb / z
    return {
        "F": float(rho * np.trapezoid(f_par * pb, x)),
        "bound": float(np.trapezoid(pb, x)),
        "x": x,
        "pb": pb,
    }


def ku_slip(ku0, gamma):
    """Eq. 3: ku(f) = ku0 exp(gamma f)."""
    return lambda f: ku0 * np.exp(np.minimum(gamma * f, 700.0))


def ku_twopath(ku1, gamma1, ku2, gamma2):
    """Eq. 2: ku(f) = ku1 exp(-gamma1 f) + ku2 exp(gamma2 f)."""
    return lambda f: ku1 * np.exp(-gamma1 * f) + ku2 * np.exp(np.minimum(gamma2 * f, 700.0))


def ku_twostate(Phi, k1, gamma1, gamma12, k2, gamma2):
    """Eq. 1: ku(f) = [Phi k1 exp(-gamma1 f) + exp(gamma12 f) k2 exp(gamma2 f)] / (Phi + exp(gamma12 f)),
    written divided through by exp(gamma12 f) so it does not overflow."""
    def ku(f):
        a = Phi * np.exp(-np.minimum(gamma12 * f, 700.0))
        return (a * k1 * np.exp(-gamma1 * f) + k2 * np.exp(np.minimum(gamma2 * f, 700.0))) / (a + 1.0)
    return ku


LAM_N_S_PER_M_TO_PN_S_PER_NM = 1e3  # 1 N s/m = 1e12 pN s / 1e9 nm
