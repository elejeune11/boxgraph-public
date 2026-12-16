# I_Na recovery curve predicted from the Q recovery curve through the figure's ordinate mapping.
import numpy as np
from scipy.interpolate import PchipInterpolator


def run(inputs, settings):
    qx = np.asarray(inputs["Q"]["x"], float)
    qy = np.asarray(inputs["Q"]["y"], float)
    o = np.argsort(qx)
    qx, qy = qx[o], qy[o]
    # equal x (none expected) would break the interpolator: average them
    ux = np.unique(qx)
    uy = np.array([qy[qx == u].mean() for u in ux])
    q = PchipInterpolator(ux, uy, extrapolate=True)
    k = (1.0 - inputs["I_ref"]) / (1.0 - inputs["Q_ref"])
    xs = [float(v) for v in inputs["at"]["x"]]
    return {"I": {"x": xs, "y": [float(1.0 - (1.0 - q(v)) * k) for v in xs]}}
