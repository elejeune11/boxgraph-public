"""Our stand-in for the k3 age polynomial the paper prints (charlton2019 p. 16, k3 ~ c0 + c1 age + c2 age^2):
a least-squares quadratic through the k3 of the baseline subjects at the database ages. Neither the paper
nor the released code says how the polynomial was obtained."""
import numpy as np


def run(inputs, settings):
    c2, c1, c0 = np.polyfit(np.asarray(inputs["k3"]["x"], float), np.asarray(inputs["k3"]["y"], float), 2)
    return {"c0": float(c0), "c1": float(c1), "c2": float(c2)}
