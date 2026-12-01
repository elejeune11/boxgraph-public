import numpy as np


def run(inputs, settings):
    x = np.asarray(inputs["xs"]["x"], float)   # s
    y = np.asarray(inputs["xs"]["y"], float)   # um
    slope = np.polyfit(x, y, 1)[0]             # um/s
    return {"v": float(-slope * 1000.0)}
