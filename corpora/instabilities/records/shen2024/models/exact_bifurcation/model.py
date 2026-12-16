# Exact linear bifurcation condition of a growing film on an infinitely deep substrate
# (Eqs. 6, 7, 11-16), as stated: compressible neo-Hookean energy of Eq. 6 in plane strain,
# isotropic growth F_g = (1 + g) I in each layer, ends constrained (total stretch 1 along X1),
# top and bottom of the homogeneous state traction free. The paper solves the 6 x 6
# determinant f(g_f, r_m, r_g, kh_f) = 0 with Mathematica and does not print it; the
# numerical scheme below (incremental equations in the current configuration, a scan in
# film strain with bisection, a minimum over kh) is the reader's.
#
# kh is k times the film thickness in the reference (ungrown) configuration, h_f of Eq. 16:
# the total stretch along X1 is 1, so k is the same in every configuration.
import math

import numpy as np
from scipy.optimize import brentq


def lame(mu, nu):
    return 2.0 * mu * nu / (1.0 - 2.0 * nu)  # Lambda: W = mu/2 (I1-2) - mu ln J + Lambda/2 (ln J)^2


def lambda2(g, mu, c, nu):
    """Elastic stretch across the layer: sigma_22 = 0 with elastic lambda_1 = 1/(1+g)."""
    lam1 = 1.0 / (1.0 + g)
    L = lame(mu, nu)

    def s22(l2):
        return mu * l2 * l2 - c + L * math.log(lam1 * l2)

    return brentq(s22, 1e-6, 1e4, xtol=1e-15, rtol=1e-15)


def moduli(g, mu, c, nu):
    """Instantaneous moduli A_piqj (current configuration) for the elastic state of growth g,
    for W = mu/2 (I1 - 2) - c ln J + Lambda/2 (ln J)^2 per unit grown volume."""
    l1 = 1.0 / (1.0 + g)
    l2 = lambda2(g, mu, c, nu)
    J = l1 * l2
    L = lame(mu, nu)
    lnJ = math.log(J)
    A1111 = (mu * l1 * l1 + c - L * lnJ + L) / J
    A2222 = (mu * l2 * l2 + c - L * lnJ + L) / J
    A1122 = L / J
    A2112 = (c - L * lnJ) / J
    A2121 = mu * l2 * l2 / J
    A1212 = mu * l1 * l1 / J
    return dict(A1111=A1111, A2222=A2222, A1122=A1122, A2112=A2112, A2121=A2121, A1212=A1212,
                lam2_total=(1.0 + g) * l2)


def roots(A):
    """s with u ~ exp(k s x2): a c s^4 + (B^2 - a d - b c) s^2 + b d = 0."""
    a, b, c, d = A["A2121"], A["A1111"], A["A2222"], A["A1212"]
    B = A["A1122"] + A["A2112"]
    r = np.roots([a * c, B * B - a * d - b * c, b * d]).astype(complex)
    sp = np.sqrt(r)  # principal root: Re >= 0
    sp = np.where(sp.real < 0, -sp, sp)
    return sp, B


def column(A, B, s, E):
    """Displacement (a1 sin, a2 cos) and traction (T1 sin, T2 cos) at a point with factor E."""
    a1 = s * B
    a2 = s * s * A["A2121"] - A["A1111"]
    T1 = A["A2121"] * s * a1 - A["A2112"] * a2
    T2 = A["A1122"] * a1 + A["A2222"] * s * a2
    return np.array([a1 * E, a2 * E, T1 * E, T2 * E], dtype=complex)


def pair(cA, cB, sA, sB):
    """Real basis of the span of two modes, smooth through coincident roots."""
    c1 = 0.5 * (cA + cB)
    ds = sA - sB
    c2 = (cA - cB) / ds if abs(ds) > 1e-12 else np.zeros(4)
    return c1.real, np.asarray(c2).real


def det_sign(gf, kh, mu_ratio, rg, nu, cs, cf):
    """Sign of the 6 x 6 determinant at film growth gf (mu_s = 1, mu_f = mu_ratio, h_f = 1;
    cs, cf: coefficients of ln J in the substrate and film energies, in units of mu_s)."""
    gs = max(rg * gf, 1e-8)  # an unstressed substrate (r_g = 0) has a double root; keep it apart
    Af = moduli(gf, mu_ratio, cf, nu)
    As = moduli(gs, 1.0, cs, nu)
    hc = kh * Af["lam2_total"]  # k times the current film thickness
    sf, Bf = roots(Af)
    ss, Bs = roots(As)
    # substrate (x2 < 0): decaying modes exp(k s x2), Re s > 0, evaluated at x2 = 0
    cs = [column(As, Bs, s, 1.0) for s in ss]
    s1, s2 = pair(cs[0], cs[1], ss[0], ss[1])
    # film: growing modes exp(k s (x2 - h)) and decaying modes exp(-k s x2)
    top_p = [column(Af, Bf, s, 1.0) for s in sf]
    bot_p = [column(Af, Bf, s, np.exp(-s * hc)) for s in sf]
    top_m = [column(Af, Bf, -s, np.exp(-s * hc)) for s in sf]
    bot_m = [column(Af, Bf, -s, 1.0) for s in sf]
    tp1, tp2 = pair(top_p[0], top_p[1], sf[0], sf[1])
    bp1, bp2 = pair(bot_p[0], bot_p[1], sf[0], sf[1])
    tm1, tm2 = pair(top_m[0], top_m[1], -sf[0], -sf[1])
    bm1, bm2 = pair(bot_m[0], bot_m[1], -sf[0], -sf[1])
    M = np.zeros((6, 6))
    # rows 0-1: traction free top; rows 2-5: continuity of displacement and traction at x2 = 0
    for j, (t, b) in enumerate([(tp1, bp1), (tp2, bp2), (tm1, bm1), (tm2, bm2)]):
        M[0:2, j] = t[2:4]
        M[2:6, j] = b[0:4]
    M[2:6, 4] = -s1
    M[2:6, 5] = -s2
    for j in range(6):
        n = np.max(np.abs(M[:, j]))
        if n > 0:
            M[:, j] /= n
    return float(np.sign(np.linalg.det(M)))


def biot_strain_substrate(nu, cs):
    """Growth g of a growing half-space at its surface (Biot) instability: 2 x 2 traction determinant."""

    def f(g):
        A = moduli(g, 1.0, cs, nu)
        s, B = roots(A)
        c = [column(A, B, x, 1.0) for x in s]
        p1, p2 = pair(c[0], c[1], s[0], s[1])
        return p1[2] * p2[3] - p1[3] * p2[2]

    gs = np.linspace(0.001, 2.0, 2000)
    vals = [f(g) for g in gs]
    for i in range(1, len(gs)):
        if np.sign(vals[i]) != np.sign(vals[i - 1]):
            return brentq(f, gs[i - 1], gs[i], xtol=1e-14)
    return None


def critical_gf_at(kh, mu_ratio, rg, nu, s):
    cs, cf = s["cs"], s["cf"]
    """Smallest film growth gf at which the determinant vanishes for this kh, or None."""
    es = [s["e_min"] * (s["e_max"] / s["e_min"]) ** (i / (s["n_e"] - 1)) for i in range(s["n_e"])]
    gfs = [e / (1.0 - e) for e in es]  # film nominal strain e = g/(1+g)
    prev_g, prev = gfs[0], det_sign(gfs[0], kh, mu_ratio, rg, nu, cs, cf)
    for g in gfs[1:]:
        cur = det_sign(g, kh, mu_ratio, rg, nu, cs, cf)
        if cur != prev:
            lo, hi = prev_g, g
            while hi - lo > s["tol"]:
                mid = 0.5 * (lo + hi)
                if det_sign(mid, kh, mu_ratio, rg, nu, cs, cf) == prev:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        prev_g, prev = g, cur
    return None


def _golden(F, a, b, n):
    gr = (math.sqrt(5) - 1) / 2
    c, d = b - gr * (b - a), a + gr * (b - a)
    fc, fd = F(c), F(d)
    for _ in range(n):
        if fc <= fd:
            b, d, fd = d, c, fc
            c = b - gr * (b - a)
            fc = F(c)
        else:
            a, c, fc = c, d, fd
            d = a + gr * (b - a)
            fd = F(d)
    return (c, fc) if fc <= fd else (d, fd)


def local_minimum(mu_ratio, rg, nu, s):
    """The interior local minimum of gf over kh > 0, as (gf, kh), or (None, None) if there is none."""
    lk = [math.log(s["kh_min"]) + (math.log(s["kh_max"]) - math.log(s["kh_min"])) * i / (s["n_kh"] - 1)
          for i in range(s["n_kh"])]
    big = 1e9
    vals = []
    for x in lk:
        v = critical_gf_at(math.exp(x), mu_ratio, rg, nu, s)
        vals.append(big if v is None else v)
    # a strict dip below both neighbours: at large kh, g_f rises to a plateau (the film's own surface
    # instability), whose equal values are not a minimum
    m = s["min_dip"]
    cands = [i for i in range(1, len(lk) - 1)
             if vals[i] < vals[i - 1] - m and vals[i] < vals[i + 1] - m and vals[i] < big]
    if not cands:
        return None, None
    i = min(cands, key=lambda j: (vals[j], j))

    def F(x):
        v = critical_gf_at(math.exp(x), mu_ratio, rg, nu, s)
        return big if v is None else v

    x, fx = _golden(F, lk[i - 1], lk[i + 1], s["n_golden"])
    if vals[i] < fx:
        x, fx = lk[i], vals[i]
    return fx, math.exp(x)


DEFAULTS = {"kh_min": 0.01, "kh_max": 20.0, "n_kh": 41, "e_min": 0.001, "e_max": 0.75,
            "n_e": 150, "tol": 1e-10, "n_golden": 40, "rg_min": 1.0, "rg_max": 10.0, "n_rg": 10,
            "rg_tol": 1e-4, "mr_min": 1.2, "mr_max": 10.0, "n_golden_mr": 16, "min_dip": 1e-6}


def settings_of(settings):
    s = {**DEFAULTS, **settings}
    for key in ("n_kh", "n_e", "n_golden", "n_rg", "n_golden_mr"):
        s[key] = int(round(s[key]))
    return s


def critical(mu_ratio, rg, nu, s):
    """Global minimum over kh in [0, oo): the local minimum or the Biot mode at kh = 0."""
    g_loc, kh_loc = local_minimum(mu_ratio, rg, nu, s)
    gs_b = biot_strain_substrate(nu, s["cs"])
    g_biot = gs_b / rg if (rg > 0 and gs_b is not None) else None
    if g_loc is None and g_biot is None:
        return None, None
    if g_loc is None or (g_biot is not None and g_biot < g_loc):
        return g_biot, 0.0
    return g_loc, kh_loc


def eps(g):
    return None if g is None else g / (1.0 + g)


def printed_setup(s, inputs):
    """Eq. 6 as printed, '- 2 log(J)': the coefficient c_log (the printed 2, its unit added) is the
    same in film and substrate; in units of mu_s it is c_log / mu_s."""
    c = inputs["c_log"] / inputs["mu_s"]
    s["cs"], s["cf"] = c, c
    s["coef"] = lambda mr: (c, c)
    return s


def corrected_setup(s, inputs):
    """'- mu log(J)': the grown state is stress free (Fig. 1); in units of mu_s, 1 and mu_f/mu_s."""
    s["cs"], s["cf"] = 1.0, inputs.get("mu_ratio", 1.0)
    s["coef"] = lambda mr: (1.0, mr)
    return s


def outputs_global(mu_ratio, rg, nu, s):
    gf, kh = critical(mu_ratio, rg, nu, s)
    if gf is None:
        return {"eps_f": None, "eps_s": None, "wavelength": None}
    # a Biot mode (kh = 0) has infinite wavelength: no finite value is given
    return {"eps_f": eps(gf), "eps_s": eps(rg * gf),
            "wavelength": (2 * math.pi / kh) if kh > 0 else None}


def outputs_local(mu_ratio, rg, nu, n_w, s):
    """The local minimum at kh != 0 (Fig. 5, Table 2): film growth, strains, model width n_w L_crw / h_f."""
    gf, kh = local_minimum(mu_ratio, rg, nu, s)
    if gf is None:
        return {"gf": None, "eps_f": None, "eps_s": None, "width": None}
    return {"gf": gf, "eps_f": eps(gf), "eps_s": eps(rg * gf), "width": n_w * 2 * math.pi / kh}


def biot_threshold(mu_ratio, nu, s):
    """Growth ratio r_g at which the local minimum at kh != 0 equals the Biot value at kh = 0
    (Sec. 3.2: the 'Biot threshold growth ratio'), by a scan in r_g and bisection on the sign."""
    gs_b = biot_strain_substrate(nu, s["cs"])
    if gs_b is None:
        return None

    def side(rg):
        g_loc, _ = local_minimum(mu_ratio, rg, nu, s)
        if g_loc is None:
            return 1  # no local minimum: the Biot mode is critical
        return 1 if g_loc > gs_b / rg else -1

    n = s["n_rg"]
    grid = [s["rg_min"] + (s["rg_max"] - s["rg_min"]) * i / (n - 1) for i in range(n)]
    prev_r, prev = grid[0], side(grid[0])
    for r in grid[1:]:
        cur = side(r)
        if cur != prev:
            lo, hi = prev_r, r
            while hi - lo > s["rg_tol"]:
                mid = 0.5 * (lo + hi)
                if side(mid) == prev:
                    lo = mid
                else:
                    hi = mid
            return 0.5 * (lo + hi)
        prev_r, prev = r, cur
    return None


def wavelength_minimum(rg, nu, s):
    """Modulus ratio mu_f/mu_s at which the critical (local-minimum) wavelength L_crw/h_f is least."""
    big = 1e9

    def F(x):
        mr = math.exp(x)
        s2 = dict(s)
        s2["cs"], s2["cf"] = s["coef"](mr)
        _, kh = local_minimum(mr, rg, nu, s2)
        return big if kh is None else 2 * math.pi / kh

    x, fx = _golden(F, math.log(s["mr_min"]), math.log(s["mr_max"]), s["n_golden_mr"])
    return None if fx >= big else math.exp(x)  # none where there is no local minimum to follow


MODES = ["sinusoidal wrinkling", "Biot mode"]
MINIMA = ["local minimum at kh != 0", "no local minimum at kh != 0"]


def mode_labels(mu_ratio, rg, nu, s):
    g_loc, _ = local_minimum(mu_ratio, rg, nu, s)
    gs_b = biot_strain_substrate(nu, s["cs"])
    g_biot = gs_b / rg if (rg > 0 and gs_b is not None) else None
    minimum = MINIMA[0] if g_loc is not None else MINIMA[1]
    if g_loc is None and g_biot is None:
        return {"mode": None, "minimum": minimum}
    if g_loc is None or (g_biot is not None and g_biot < g_loc):
        return {"mode": MODES[1], "minimum": minimum}
    return {"mode": MODES[0], "minimum": minimum}


def run(inputs, settings):
    s = printed_setup(settings_of(settings), inputs)
    return outputs_global(inputs["mu_ratio"], inputs["rg"], inputs["nu"], s)
