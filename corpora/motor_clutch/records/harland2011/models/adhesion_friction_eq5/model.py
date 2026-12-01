# b(E) = Nac kbar [C E / (C E + 3 kbar)] (ka / kd0) / (ka + kd0), C = 2 pi R  (Eqs. 3 and 5).
# Units: C [nm] * E [Pa] = 1e-9 N/m = 1e-6 pN/nm. Works elementwise on numpy arrays of E.
import math


def run(inputs, settings):
    C = 2.0 * math.pi * inputs["R"]
    CE = C * inputs["E"] * 1e-6  # pN/nm
    kb, ka, kd = inputs["kbar"], inputs["ka"], inputs["kd0"]
    return {"b": inputs["Nac"] * kb * CE / (CE + 3.0 * kb) * (ka / kd) / (ka + kd)}


def symbolic():
    import sympy as sp
    Nac, kbar, R, ka, kd0, E = sp.symbols("Nac kbar R ka kd0 E", positive=True)
    CE = 2 * sp.pi * R * E * sp.Rational(1, 10**6)
    return {"b": Nac * kbar * CE / (CE + 3 * kbar) * (ka / kd0) / (ka + kd0)}
