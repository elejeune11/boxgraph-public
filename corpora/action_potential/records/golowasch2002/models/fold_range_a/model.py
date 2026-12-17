# Ratio of the largest to the smallest value of a set of measurements.
def run(inputs, settings):
    ys = [v for v in inputs["g"]["y"] if v is not None]
    return {"fold": max(ys) / min(ys)}
