import math


def run(inputs, settings):
    # pool per-age groups: N-weighted mean, and SD from within-group variance plus between-group spread
    n = dict(zip(inputs["n"]["x"], inputs["n"]["y"]))
    m = dict(zip(inputs["m"]["x"], inputs["m"]["y"]))
    s = dict(zip(inputs["s"]["x"], inputs["s"]["y"]))
    ages = sorted(set(n) & set(m) & set(s))
    total = sum(n[a] for a in ages)
    mean = sum(n[a] * m[a] for a in ages) / total
    var = sum(n[a] * (s[a] ** 2 + (m[a] - mean) ** 2) for a in ages) / total
    return {"mean_all": mean, "sd_all": math.sqrt(var)}
