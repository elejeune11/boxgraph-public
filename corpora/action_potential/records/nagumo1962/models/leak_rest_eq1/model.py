# Leakage potential V_L for which the space-clamped H-H equations (1), with the paper's rate
# constants, are at rest (I = 0, dV/dt = 0, gates at their steady values) at V = 0, the resting
# potential by the paper's definition of V. Port units: mS/cm^2 (= mmho/cm^2) and mV.
import math


def _rates(V):
    am = 0.1 * (V + 25.0) / (math.exp((V + 25.0) / 10.0) - 1.0)
    bm = 4.0 * math.exp(V / 18.0)
    ah = 0.07 * math.exp(V / 20.0)
    bh = 1.0 / (math.exp((V + 30.0) / 10.0) + 1.0)
    an = 0.01 * (V + 10.0) / (math.exp((V + 10.0) / 10.0) - 1.0)
    bn = 0.125 * math.exp(V / 80.0)
    return am, bm, ah, bh, an, bn


def run(inputs, settings):
    V = 0.0
    am, bm, ah, bh, an, bn = _rates(V)
    m, h, n = am / (am + bm), ah / (ah + bh), an / (an + bn)
    i_na = inputs["gNa"] * m ** 3 * h * (V - inputs["VNa"])
    i_k = inputs["gK"] * n ** 4 * (V - inputs["VK"])
    return {"VL": V + (i_na + i_k) / inputs["gL"]}
