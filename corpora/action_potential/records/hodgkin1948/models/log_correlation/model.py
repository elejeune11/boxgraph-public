# Product-moment (Pearson) correlation of log10(response time) with log10(repetition
# interval), one point per row of Table 1. The base of the logarithm does not change r.
# Every row is used as one point; the paper brackets two pairs of rows as the same axon at
# different times and does not say whether they were pooled (question q_corr_rows).
import math


def run(inputs, settings):
    x = [math.log10(v) for v in inputs["T"]["x"]]
    y = [math.log10(v) for v in inputs["T"]["y"]]
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return {"r": sxy / math.sqrt(sxx * syy)}
