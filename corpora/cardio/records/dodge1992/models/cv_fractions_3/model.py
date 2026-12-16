# Share (%) of locations with SD/mean below 0.25 and below 0.20, pooled over three (mean, SD) curve
# pairs; a location counts when its pair lists both a mean and an SD. 1e-9 margin as in cv_fractions.

EPS = 1e-9


def _below(cv, thr, strict):
    return cv < thr - EPS if strict else cv <= thr + EPS


def run(inputs, settings):
    cvs = []
    for k in ("1", "2", "3"):
        sd = dict(zip(inputs["S" + k]["x"], inputs["S" + k]["y"]))
        cvs += [sd[x] / y for x, y in zip(inputs["M" + k]["x"], inputs["M" + k]["y"]) if x in sd]
    strict = settings.get("strict", True)
    n = len(cvs)
    return {"f25": 100 * sum(_below(c, 0.25, strict) for c in cvs) / n,
            "f20": 100 * sum(_below(c, 0.20, strict) for c in cvs) / n}
