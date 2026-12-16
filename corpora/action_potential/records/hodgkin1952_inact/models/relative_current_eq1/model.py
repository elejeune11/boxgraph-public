import math


def _h(Vh, V):
    return 1.0 / (1.0 + math.exp((Vh - V) / 7.0))


def run(inputs, settings):
    # test-pulse sodium current after a long conditioning step V1, relative to no step (V = 0)
    ratio = _h(inputs["Vh"], inputs["V1"]) / _h(inputs["Vh"], 0.0)
    return {"reduction": 100.0 * (1.0 - ratio), "increase": 100.0 * (ratio - 1.0)}
