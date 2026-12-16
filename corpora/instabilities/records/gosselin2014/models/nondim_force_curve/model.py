# A measured force history C0(t) made dimensionless as in Fig. 4(a): bending length
# l = (B / (zeta U))^(1/3) (Eq. 1), time tU/l, force C0 l^2 / B. The dimensional curve is
# interpolated linearly at t = x l / U for each x of the printed dimensionless curve `at`.
# Ports: C0 in N against t in s; U in mm/s; B in N mm^2; zeta in Pa s.
import numpy as np


def bending_length_m(B_Nmm2, zeta_Pas, U_mms):
    return (B_Nmm2 * 1e-6 / (zeta_Pas * U_mms * 1e-3)) ** (1.0 / 3.0)


def run(inputs, settings):
    U = float(inputs["U"])
    B = float(inputs["B"]) * 1e-6  # N m^2
    l = bending_length_m(float(inputs["B"]), float(inputs["zeta"]), U)
    t = np.asarray(inputs["C0"]["x"], float)
    c = np.asarray(inputs["C0"]["y"], float)
    o = np.argsort(t)
    t, c = t[o], c[o]
    xs = [float(v) for v in inputs["at"]["x"]]
    ys = []
    for x in xs:
        ts = x * l / (U * 1e-3)
        ys.append(float(np.interp(ts, t, c)) * l ** 2 / B if t[0] <= ts <= t[-1] else None)
    return {"F": {"x": xs, "y": ys}}
