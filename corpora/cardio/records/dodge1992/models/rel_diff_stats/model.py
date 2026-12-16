# Relative difference (%) of a group's diameter from the reference at each subsegment both curves list,
# then its mean and sample SD over those subsegments.
import math


def run(inputs, settings):
    ref = dict(zip(inputs["REF"]["x"], inputs["REF"]["y"]))
    d = [100 * (y / ref[x] - 1) for x, y in zip(inputs["G"]["x"], inputs["G"]["y"]) if x in ref]
    n = len(d)
    m = sum(d) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in d) / (n - 1))
    return {"mean": m, "sd": sd}
