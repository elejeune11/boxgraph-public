import math

K2 = 1.0  # the printed exp(-t): rate 1 per usec


def run(inputs, settings):
    A, k, T = inputs["A"], inputs["k"], inputs["T"]
    t_peak = math.log(K2 / k) / (K2 - k)
    I_peak = A * (math.exp(-k * t_peak) - math.exp(-K2 * t_peak))
    # mA/cm2 x us = nC/cm2
    Q = A * ((1 - math.exp(-k * T)) / k - (1 - math.exp(-K2 * T)) / K2)
    return {"I_peak": I_peak, "Q": Q}
