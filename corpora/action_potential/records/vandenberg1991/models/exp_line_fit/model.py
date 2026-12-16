# Least-squares fit of ln k = ln A + q V/(RT/F) to the points of a curve (V in mV, k in 1/s).
import numpy as np


def run(inputs, settings):
    V = np.asarray(inputs["k"]["x"], dtype=float)
    k = np.asarray(inputs["k"]["y"], dtype=float)
    slope, icpt = np.polyfit(V, np.log(k), 1)
    return {"q": float(slope * inputs["RT_F"]), "A": float(np.exp(icpt))}
