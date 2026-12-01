import math

from scipy.special import lambertw


def run(inputs, settings):
    ron = inputs["ron"]
    w = float(lambertw(ron / math.e).real)
    return {"fmax": w, "rstar": ron / w}
