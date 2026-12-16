import math


def pool(ms, ss, ns):
    n = sum(ns)
    mean = sum(ni * mi for mi, ni in zip(ms, ns)) / n
    ss_tot = sum((ni - 1) * si**2 + ni * (mi - mean) ** 2 for mi, si, ni in zip(ms, ss, ns))
    return {"mean": mean, "sd": math.sqrt(ss_tot / (n - 1)), "n": float(n)}


def run(inputs, settings):
    k = range(1, 5)
    return pool([inputs[f"m{i}"] for i in k], [inputs[f"s{i}"] for i in k], [inputs[f"n{i}"] for i in k])
