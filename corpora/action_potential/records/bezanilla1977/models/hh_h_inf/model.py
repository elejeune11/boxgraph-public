# h_inf from the 1952 rate expressions; potentials in mV, rates in 1/ms.
import math


def run(inputs, settings):
    dep = inputs["V"] - inputs["V_rest"]
    ah = inputs["ah_coef"] * math.exp(-dep / inputs["ah_scale"])
    bh = inputs["bh_max"] / (math.exp((inputs["bh_offset"] - dep) / inputs["bh_scale"]) + 1.0)
    return {"h": ah / (ah + bh)}
