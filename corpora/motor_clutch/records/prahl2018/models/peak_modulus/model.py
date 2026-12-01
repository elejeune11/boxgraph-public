# The gel modulus (x) of the largest mean strain energy (y) among the measured gels.


def run(inputs, settings):
    pts = [(y, x) for x, y in zip(inputs["U"]["x"], inputs["U"]["y"]) if y is not None]
    return {"E_max": max(pts)[1]}
