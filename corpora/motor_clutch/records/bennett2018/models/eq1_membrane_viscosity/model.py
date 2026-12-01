# Eq. 1, D = kB T lambda / (4 pi (eta_m h) R), solved for the product eta_m h.
# Port units: D um^2/s, T K, lambda nm, R nm; output Pa s m (= N s/m).
import math

KB = 1.380649e-23  # J/K


def run(inputs, settings):
    D = inputs["D"] * 1e-12        # um^2/s -> m^2/s
    lam = inputs["lam"] * 1e-9     # nm -> m
    R = inputs["R"] * 1e-9         # nm -> m
    return {"eta_h": KB * inputs["T"] * lam / (4 * math.pi * D * R)}


def symbolic():
    import sympy as sp
    D, T, lam, R = sp.symbols("D T lam R", positive=True)
    return {"eta_h": sp.Rational(1380649, 10**29) * T * lam * 1e-9 / (4 * sp.pi * D * 1e-12 * R * 1e-9)}
