# Pearson's r of the paired (TMR, IMR) measurements, one point per pair. Units: x mmHg min/mL, y mmHg s
# (r does not depend on them).
import math


def run(inputs, settings):
    x, y = inputs["P"]["x"], inputs["P"]["y"]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    return {"r": sxy / math.sqrt(sxx * syy)}
