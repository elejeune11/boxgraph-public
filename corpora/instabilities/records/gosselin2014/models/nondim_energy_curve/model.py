# A measured bending-energy history K(t) made dimensionless as in Fig. 4(b): bending length
# l = (B / (zeta U))^(1/3) (Eq. 1), time tU/l, energy K l / B. The dimensional curve is
# interpolated linearly at t = x l / U for each x of the printed dimensionless curve `at`.
# Ports: K in mJ against t in s; U in mm/s; B in N mm^2; zeta in Pa s.
import numpy as np


def run(inputs, settings):
    U = float(inputs["U"])
    B = float(inputs["B"]) * 1e-6  # N m^2
    l = (B / (float(inputs["zeta"]) * U * 1e-3)) ** (1.0 / 3.0)  # m
    t = np.asarray(inputs["K"]["x"], float)
    k = np.asarray(inputs["K"]["y"], float) * 1e-3  # J
    o = np.argsort(t)
    t, k = t[o], k[o]
    xs = [float(v) for v in inputs["at"]["x"]]
    ys = []
    for x in xs:
        ts = x * l / (U * 1e-3)
        ys.append(float(np.interp(ts, t, k)) * l / B if t[0] <= ts <= t[-1] else None)
    return {"K": {"x": xs, "y": ys}}
