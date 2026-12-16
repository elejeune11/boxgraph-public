import math


def run(inputs, settings):
    alpha = inputs["phi"] / 90.0
    omega = 2.0 * math.pi * inputs["f"]
    T = inputs["T"]
    # C_T = K T^(1-a)/Gamma(2-a);  C_f = K omega^(a-1) sin(a pi/2)
    K = inputs["C_T"] * math.gamma(2.0 - alpha) / T ** (1.0 - alpha)
    return {"C_f": K * omega ** (alpha - 1.0) * math.sin(alpha * math.pi / 2.0)}
