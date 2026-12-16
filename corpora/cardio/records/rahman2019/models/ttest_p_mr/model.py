import math

from scipy import stats


def run(inputs, settings):
    # unpaired two-sample Student's t test with pooled variance, two-sided, from mean, sample SD and n
    m1, s1, n1 = inputs["m1"], inputs["s1"], inputs["n1"]
    m2, s2, n2 = inputs["m2"], inputs["s2"], inputs["n2"]
    df = n1 + n2 - 2
    sp = math.sqrt(((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / df)
    t = (m2 - m1) / (sp * math.sqrt(1 / n1 + 1 / n2))
    return {"P": float(2 * stats.t.sf(abs(t), df))}
