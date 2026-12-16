# Mean and s.e.m. of the dots plotted over each bar, grouped by their bar number (x).
import math


def group_stats(x, y, n_stated):
    groups = {}
    for xi, yi in zip(x, y):
        groups.setdefault(int(round(xi)), []).append(yi)
    keys = sorted(groups)
    mean, sem_dots, sem_n = [], [], []
    for k in keys:
        v = groups[k]
        m = len(v)
        mu = sum(v) / m
        sd = math.sqrt(sum((a - mu) ** 2 for a in v) / (m - 1)) if m > 1 else float("nan")
        mean.append(mu)
        sem_dots.append(sd / math.sqrt(m))
        sem_n.append(sd / math.sqrt(n_stated))
    xs = [float(k) for k in keys]
    return {"mean": {"x": xs, "y": mean}, "sem_dots": {"x": xs, "y": sem_dots}, "sem_n": {"x": xs, "y": sem_n}}


def run(inputs, settings):
    c = inputs["P"]
    return group_stats(c["x"], c["y"], inputs["n"])
