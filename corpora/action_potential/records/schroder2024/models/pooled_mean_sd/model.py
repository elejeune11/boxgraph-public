# Pooling per-condition means m_k and SDs s_k (equal sample sizes per condition) into the mean and SD of
# the pooled sample: law of total variance with population (1/K) weights. The within-condition SDs of
# Table S11 are about 0.01 against between-condition differences of order 10, so the pooled SD is in
# effect the population SD of the four condition means.
import math


def run(inputs, settings):
    m = list(inputs["m"]["y"])
    s = list(inputs["s"]["y"])
    k = len(m)
    mean = sum(m) / k
    var = sum(x * x for x in s) / len(s) + sum((x - mean) ** 2 for x in m) / k
    return {"mean": mean, "sd": math.sqrt(var)}
