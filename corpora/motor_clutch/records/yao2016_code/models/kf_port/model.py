# Python port of talin_domain_kf_f1.m (lines 1-32) of the yao2016 released code.
# Refolding rate of a talin rod unit at force f:
#   kf(f) = k0 exp(-(int_0^f x2(f') df' - int_0^f x0(f') df') / Kt)
# x2(f): extension of the unfolded peptide, the inverse of the Marko-Siggia force-extension
#   fx2(x) = (Kt/A) (x/L2 + 1/(4 (1 - x/L2)^2) - 1/4), inverted by a cubic spline through
#   n_tmp+1 points x = 0.999999 (i-1) L2/n_tmp (lines 9, 13-15, 25, 28);
# x0(f): extension of the transition state, a rigid body of size L0 made extensible by (1 + f/f_0)
#   (line 10).
# The spline xfm0 / fx0_spline of lines 11-26 is built in the code but never used; it is not ported.
# MATLAB's spline() is the not-a-knot cubic spline, as scipy's CubicSpline default; MATLAB's
# integral() of the spline is computed here as the spline's exact integral, and the integral of x0
# with QUADPACK (both adaptive quadratures in MATLAB).
# Units: f pN, k0 1/s, L0 and L2 nm, Kt pN nm, A nm, f_0 pN.
import math

import numpy as np
from scipy.integrate import quad
from scipy.interpolate import CubicSpline


def xf2_spline(L2, Kt, A, n_tmp):
    """Lines 9, 13-15, 25: spline of extension against force of the unfolded peptide."""
    i = np.arange(n_tmp + 1)
    x = 0 + 0.999999 * i * L2 / n_tmp
    fx = (Kt / A) * (x / L2 + 1.0 / (4.0 * (1.0 - x / L2) ** 2) - 0.25)
    return CubicSpline(fx, x)


def refold_rate(f, k0, L0, L2, Kt, A, f_0, n_tmp, spline=None):
    """Line 31: kf_f(k0, f)."""
    sp = spline if spline is not None else xf2_spline(L2, Kt, A, n_tmp)

    def xf0(ff):
        return (L0 / math.tanh(ff * L0 / Kt) - Kt / ff) * (1.0 + ff / f_0)

    i2 = float(sp.integrate(0.0, f))
    i0 = quad(xf0, 0.0, f, epsabs=1e-10, epsrel=1e-10, limit=200)[0]
    return k0 * math.exp(-(i2 - i0) / Kt)


def run(inputs, settings):
    kf = refold_rate(inputs["f"], inputs["k0"], inputs["L0"], inputs["L2"], inputs["Kt"],
                     inputs["A"], inputs["f_0"], int(settings.get("n_tmp", 10000)))
    return {"kf": kf}
