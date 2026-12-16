# The usual large-sample test of a Spearman coefficient; SPSS reports this t approximation.
import math

from scipy import stats


def run(inputs, settings):
    r, n = inputs["rho"], inputs["n"]
    t = abs(r) * math.sqrt(n - 2) / math.sqrt(1.0 - r * r)
    return {"P": float(2.0 * stats.t.sf(t, n - 2))}
