import math

from scipy.special import lambertw


def run(inputs, settings):
    ron = inputs["ron"]
    return {"fmax": float(lambertw(ron).real), "rstar": ron / float(lambertw(ron / math.e).real)}
