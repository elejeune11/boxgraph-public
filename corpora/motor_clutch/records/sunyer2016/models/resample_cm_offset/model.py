import numpy as np


def run(inputs, settings):
    src, grid = inputs["src"], inputs["grid"]
    order = np.argsort(src["x"])
    xs = np.log10(np.asarray(src["x"], float)[order])
    ys = np.asarray(src["y"], float)[order]
    xg = [float(x) for x in grid["x"]]
    return {"y": {"x": xg, "y": [float(v) for v in np.interp(np.log10(xg), xs, ys)]}}
