# Plateau above V_flat, and the potential halfway down to it.
import numpy as np


def run(inputs, settings):
    V = np.asarray(inputs["I"]["x"], float)
    y = np.asarray(inputs["I"]["y"], float)
    k = np.argsort(V)
    V, y = V[k], y[k]
    flat = float(y[V > settings["V_flat"]].mean())
    half = (1.0 + flat) / 2.0
    i = int(np.nonzero(y < half)[0][0])
    mid = V[i - 1] + (y[i - 1] - half) / (y[i - 1] - y[i]) * (V[i] - V[i - 1])
    return {"inactivated": 1.0 - flat, "V_mid": float(mid)}
