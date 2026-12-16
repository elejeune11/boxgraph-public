# Mean of the OFF:ON ratios plotted at pulse durations of t_min (ms) or more.
import numpy as np


def run(inputs, settings):
    x = np.asarray(inputs["r"]["x"], float)
    y = np.asarray(inputs["r"]["y"], float)
    return {"r_long": float(y[x >= float(settings.get("t_min", 5.0))].mean())}
