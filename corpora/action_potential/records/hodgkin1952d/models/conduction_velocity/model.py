# Eqn. (34), p. 528: theta = sqrt(K a / (2 R2 C_M)).
# Port units: K 1/msec, a um, R2 ohm*cm, C_M uF/cm2 -> theta m/s.
import math


def run(inputs, settings):
    K = inputs["K"] * 1e3                # 1/s
    a = inputs["a"] * 1e-4               # cm
    CM = inputs["CM"] * 1e-6             # F/cm2
    theta_cm_s = math.sqrt(K * a / (2 * inputs["R2"] * CM))
    return {"theta": theta_cm_s / 100.0}


def symbolic():
    import sympy as sp
    K, a, R2, CM = sp.symbols("K a R2 CM", positive=True)
    return {"theta": sp.sqrt(K * 1e3 * a * 1e-4 / (2 * R2 * CM * 1e-6)) / 100}
