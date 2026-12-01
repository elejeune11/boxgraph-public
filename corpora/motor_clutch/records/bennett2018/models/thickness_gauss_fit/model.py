# A Gaussian A exp(-(h - h0)^2 / (2 s^2)) fitted by least squares to the histogram bars (bin centre h in nm,
# frequency in per cent), as the Fig. 2 caption says ("fitted to Gaussian distributions"). The fitting
# software and weighting are not stated; unweighted least squares on the bar heights is the reader's
# choice (GraphPad's default for a Gaussian fit to a histogram).
import numpy as np
from scipy.optimize import curve_fit


def _g(h, A, h0, s):
    return A * np.exp(-((h - h0) ** 2) / (2 * s ** 2))


def run(inputs, settings):
    h = np.asarray(inputs["hist"]["x"], float)
    f = np.asarray(inputs["hist"]["y"], float)
    i = int(np.argmax(f))
    m = float(np.sum(h * f) / np.sum(f))
    sd = float(np.sqrt(np.sum(f * (h - m) ** 2) / np.sum(f)))
    p, _ = curve_fit(_g, h, f, p0=[f[i], h[i], max(sd, 0.1)], maxfev=20000)
    return {"h0": float(p[1]), "s": float(abs(p[2]))}
