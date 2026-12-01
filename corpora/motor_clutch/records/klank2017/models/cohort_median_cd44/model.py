# The cohort's relative CD44 as the median over its cell lines: Fig. 1B lists two lines per cohort,
# in the order KO, WT, KO+CD44, WT+CD44 (lines 1-2, 3-4, 5-6, 7-8); the median of two is their mean.
import statistics


def run(inputs, settings):
    d = inputs["density"]
    by_line = {int(round(x)): y for x, y in zip(d["x"], d["y"])}
    xs, ys = [], []
    for k in (1, 2, 3, 4):
        vals = [by_line[i] for i in (2 * k - 1, 2 * k) if i in by_line]
        if vals:
            xs.append(float(k))
            ys.append(statistics.median(vals))
    return {"cd44": {"x": xs, "y": ys}}
