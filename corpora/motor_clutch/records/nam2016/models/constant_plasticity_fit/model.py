import numpy as np


def run(inputs, settings):
    s = np.asarray(inputs["D_obs"]["x"], float)
    y = np.asarray(inputs["D_obs"]["y"], float)
    c = float(np.mean(y))                      # the least-squares constant
    return {"D_fit": {"x": list(s), "y": [c] * len(s)}, "c": c}
