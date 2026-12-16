# Means of a histogram of counts n with proportions P(n); normalised by the plotted total
# (the histogram stops at n = 10).
import numpy as np


def run(inputs, settings):
    n = np.asarray(inputs["P"]["x"], dtype=float)
    p = np.clip(np.asarray(inputs["P"]["y"], dtype=float), 0.0, None)
    tot = p.sum()
    s = (n * p).sum()
    nb = p[n >= 0.5].sum()
    return {"n_record": float(s / tot), "n_nonblank": float(s / nb)}
