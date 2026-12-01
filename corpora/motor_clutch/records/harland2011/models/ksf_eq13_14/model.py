# k_sf = k_ac / 2 (Eq. 13), k_ac = p_min + (p_max - p_min) / (1 + exp(-gamma (E - E0))) per unit area (Eq. 14;
# the printed "dx dy" turns the density into a rate for an area element; the density is computed here).
# expit avoids overflow when gamma (E - E0) is large, as it is with the printed gamma.
from scipy.special import expit


def kac(inputs, E):
    return inputs["pmin"] + (inputs["pmax"] - inputs["pmin"]) * expit(inputs["gamma"] * (E - inputs["E0"]))


def run(inputs, settings):
    return {"ksf": 0.5 * float(kac(inputs, inputs["E"]))}
