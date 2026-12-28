# Scheme II (four independent identical transitions + a concerted transition L), equilibrium Po by
# Eq. 1, scaled to its maximum L/(1+L), fitted by Eq. 3 with n*z fixed at the model's total charge.
# K0 of each curve is set, as the Fig. 2 legend says, so that the limiting (scaled) Po at low voltage
# equals that of the reference trace: (1+L) K0^4 = (1+L_ref) K0_ref^4.
import numpy as np
from scipy.optimize import least_squares


def _po_scheme2(V, L, K0, zs, VT):
    K = K0 * np.exp(zs * V / VT)
    w = np.array([np.ones_like(K), 4 * K, 6 * K**2, 4 * K**3, K**4, L * K**4])
    return w[5] / w.sum(axis=0) / (L / (1.0 + L))


def run(inputs, settings):
    L, Lr, K0r = inputs["L"], inputs["L_ref"], inputs["K0_ref"]
    zs, Z, VT = inputs["zs"], inputs["Ztot"], inputs["VT"]
    V = np.arange(settings["v_min"], settings["v_max"] + 1e-9, settings["dv"])
    K0 = K0r * ((1.0 + Lr) / (1.0 + L)) ** (1.0 / 4)   # fourth root: K enters the limiting Po as K^4 (four transitions)
    y = _po_scheme2(V, L, K0, zs, VT)

    def res(p):
        n, lnK = p
        z = Z / n
        return (1.0 / (1.0 + np.exp(-lnK) * np.exp(-z * V / VT))) ** n - y

    fit = least_squares(res, [2.0, np.log(1000.0)], bounds=([settings["n_min"], -settings["lnK_max"]], [settings["n_max"], settings["lnK_max"]]), xtol=1e-14, ftol=1e-14, gtol=1e-14)
    return {"n": float(fit.x[0])}
