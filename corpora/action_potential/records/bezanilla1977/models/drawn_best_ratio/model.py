# rms distance of each drawn curve from the drawn h_inf, on a 1-mV grid.
import numpy as np


def run(inputs, settings):
    V = np.arange(settings["V_from"], settings["V_to"] + 0.5, 1.0)

    def at(curve):
        k = np.argsort(curve["x"])
        return np.interp(V, np.asarray(curve["x"], float)[k], np.asarray(curve["y"], float)[k])

    h = at(inputs["h"])
    rms = {n: float(np.sqrt(((at(inputs["k" + n]) - h) ** 2).mean())) for n in ("500", "1000", "5000")}
    return {"best": min(rms, key=rms.get)}
