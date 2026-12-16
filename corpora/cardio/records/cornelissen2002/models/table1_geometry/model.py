# Table 1 from the design of the dilated tree (p. 2): uniform pressure drop from P_in to the outflow of
# the ninth compartment, mean pressure of each unit at the middle of its drop, passive diameter
# d_i = d_anat,i {0.705 + 0.363 [P_i/(22.7 + P_i)]} (ref 5), flow per unit Q_i ~ d_i^2.138 (Stepp),
# equal total flow Q_i N_i in every compartment (N_1 = 1), and L_i from Eq. 1 with R_i = dP/(Q_i N_i).
# Eq. 2 as printed (prefactor inside the bracket); viscosity taken in Pa*s.
# Units: um, mmHg, ml/s in; N dimensionless, L in um out.
import math

MMHG_PA = 133.322387415


def eta_printed(d, c):
    x = (d / (d - 1.1)) ** 2
    es = 6.0 * math.exp(-0.085 * d) + 3.2 - 2.44 * math.exp(-0.06 * d ** 0.645)
    return (1.0 + (c * es - 1.0) * x) * x


def geometry(inputs, eta):
    xs, da = inputs["danat"]["x"], inputs["danat"]["y"]
    n = len(da)
    order = sorted(range(n), key=lambda k: xs[k])
    dP = (inputs["P_in"] - inputs["P_out9"]) / n
    d = {}
    for rank, k in enumerate(order):
        P = inputs["P_in"] - (rank + 0.5) * dP
        d[k] = da[k] * (0.705 + 0.363 * P / (22.7 + P))
    d1 = d[order[0]]
    N, L = [], []
    for k in order:
        Nk = (d1 / d[k]) ** inputs["q_exp"]
        Lk = (dP * MMHG_PA) * Nk * math.pi * (d[k] * 1e-6) ** 4 / (128.0 * eta(d[k]) * inputs["Q_total"] * 1e-6)
        N.append(Nk)
        L.append(Lk * 1e6)
    x = [xs[k] for k in order]
    return {"N": {"x": x, "y": N}, "L": {"x": x, "y": L}}


def run(inputs, settings):
    return geometry(inputs, lambda d: eta_printed(d, inputs["eta_c"]))
