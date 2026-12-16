import math


def run(inputs, settings):
    ms = [inputs[f"m{i}"] for i in range(1, 4)]
    ss = [inputs[f"s{i}"] for i in range(1, 4)]
    ns = [inputs[f"n{i}"] for i in range(1, 4)]
    n = sum(ns)
    mean = sum(ni * mi for mi, ni in zip(ms, ns)) / n
    ss_tot = sum((ni - 1) * si**2 + ni * (mi - mean) ** 2 for mi, si, ni in zip(ms, ss, ns))
    return {"mean": mean, "sd": math.sqrt(ss_tot / (n - 1)), "n": float(n)}
