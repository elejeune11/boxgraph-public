# d k_ac / dE of Eq. 14: (p_max - p_min) gamma s (1 - s), s = 1 / (1 + exp(-gamma (E - E0))).
from scipy.special import expit


def run(inputs, settings):
    s = float(expit(inputs["gamma"] * (inputs["E"] - inputs["E0"])))
    return {"dkdE": (inputs["pmax"] - inputs["pmin"]) * inputs["gamma"] * s * (1.0 - s)}
