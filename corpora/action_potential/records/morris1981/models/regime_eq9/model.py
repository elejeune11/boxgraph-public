# The character of the singular point(s) of the V,N reduced system (Eq. 9), by the paper's own rule
# (pp. 14-16, Eqs. 13, 16, 17; Fig. 12 caption): linearize Eq. 9 about each singular point and take the
# eigenvalues p of Eq. 13.
#   one singular point, unstable (Re p > 0)           -> "limit-cycle oscillation"  (p. 16: "Since for values
#                                                         of I satisfying Eq. 16, this singular point is
#                                                         unstable, we obtain a stable limit cycle")
#   one singular point, stable focus (p complex,
#   Re p < 0)                                          -> "damped oscillation"       (Eq. 17)
#   one singular point, stable node (p real, < 0)      -> "no oscillation"
#   three singular points, all stable nodes or saddles -> "no oscillation"           (Fig. 12b: bistable, the
#                                                         system "cannot oscillate")
#   anything else (a tangency, a focus or unstable point among several) -> None
# Eq. 9: C dV/dt = I - gL (V - VL) - gCa M_inf(V) (V - VCa) - gK N (V - VK)
#        dN/dt   = lambda_N(V) (N_inf(V) - N),  lambda_N = lambdabar_N cosh((V - V3)/(2 V4))
# Units: I uA/cm2, C uF/cm2, g mmho/cm2, V mV, t in ms. lambdabar_N is in s^-1 as listed (p. 2) and is
# applied per ms (x 1e-3), as in vn_reduced_eq9; the variant regime_eq9_ms applies it per ms.
import math

from scipy.optimize import brentq

REGIMES = ["no oscillation", "damped oscillation", "limit-cycle oscillation"]


def xinf(V, Vh, Vs):
    return 0.5 * (1.0 + math.tanh((V - Vh) / Vs))


def dxinf(V, Vh, Vs):
    return (1.0 - math.tanh((V - Vh) / Vs) ** 2) / (2.0 * Vs)


def current_balance(V, p):
    """dV/dt * C on the N nullcline N = N_inf(V): zero at a singular point."""
    return (p["I"] - p["gL"] * (V - p["VL"]) - p["gCa"] * xinf(V, p["V1"], p["V2"]) * (V - p["VCa"])
            - p["gK"] * xinf(V, p["V3"], p["V4"]) * (V - p["VK"]))


def singular_points(p, settings):
    lo, hi, step = settings["V_min"], settings["V_max"], settings["V_step"]
    n = int(round((hi - lo) / step))
    roots = []
    prev_v, prev_g = lo, current_balance(lo, p)
    for i in range(1, n + 1):
        v = lo + i * step
        g = current_balance(v, p)
        if g == 0.0:
            roots.append(v)
        elif prev_g != 0.0 and (g > 0) != (prev_g > 0):
            roots.append(brentq(current_balance, prev_v, v, args=(p,), xtol=1e-12))
        prev_v, prev_g = v, g
    return roots


def character(V, p, factor):
    """'saddle', 'unstable', 'focus' (stable) or 'node' (stable) of the singular point at V."""
    N = xinf(V, p["V3"], p["V4"])
    lam = p["lamN"] * factor * math.cosh((V - p["V3"]) / (2.0 * p["V4"]))
    a = (-p["gL"] - p["gCa"] * (dxinf(V, p["V1"], p["V2"]) * (V - p["VCa"]) + xinf(V, p["V1"], p["V2"]))
         - p["gK"] * N) / p["C"]
    b = -p["gK"] * (V - p["VK"]) / p["C"]
    c = lam * dxinf(V, p["V3"], p["V4"])
    d = -lam
    tr, det = a + d, a * d - b * c
    if det < 0:
        return "saddle"
    if tr > 0:
        return "unstable"
    if tr * tr - 4.0 * det < 0:
        return "focus"
    return "node"


def regime(p, factor, settings):
    pts = singular_points(p, settings)
    kinds = [character(V, p, factor) for V in pts]
    if len(kinds) == 1:
        return {"unstable": "limit-cycle oscillation", "focus": "damped oscillation",
                "node": "no oscillation"}.get(kinds[0])
    if len(kinds) == 3 and all(k in ("node", "saddle") for k in kinds):
        return "no oscillation"
    return None


def run(inputs, settings):
    return {"regime": regime(dict(inputs), 1e-3, settings)}
