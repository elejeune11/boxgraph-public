# Mean and sample SD (n - 1) of the Bland-Altman differences read from Fig. 4B. Markers hidden in the
# dense cluster are not read, so the sample is the visible subset of the 187 segments.


def run(inputs, settings):
    y = inputs["D"]["y"]
    n = len(y)
    m = sum(y) / n
    return {"mean": m, "sd": (sum((v - m) ** 2 for v in y) / (n - 1)) ** 0.5}
