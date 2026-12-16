from statistics import NormalDist


def run(inputs, settings):
    # half-width, in SDs, of the two-sided normal interval with the given coverage (percent)
    p = inputs["level"] / 100.0
    return {"z": NormalDist().inv_cdf(1.0 - (1.0 - p) / 2.0)}
