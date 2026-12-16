# Share (%) of locations with SD/mean below 0.25 and below 0.20, over the locations both curves list
# (optionally only the ordinals in settings["select"]). Ties at a threshold count as below only when
# settings["strict"] is false; a 1e-9 margin keeps ratios like 0.5/2.5 exactly at the threshold.

EPS = 1e-9


def _below(cv, thr, strict):
    return cv < thr - EPS if strict else cv <= thr + EPS


def run(inputs, settings):
    sd = dict(zip(inputs["S"]["x"], inputs["S"]["y"]))
    sel = settings.get("select")
    cvs = [sd[x] / y for x, y in zip(inputs["M"]["x"], inputs["M"]["y"])
           if x in sd and (sel is None or int(round(x)) in sel)]
    strict = settings.get("strict", True)
    n = len(cvs)
    return {"f25": 100 * sum(_below(c, 0.25, strict) for c in cvs) / n,
            "f20": 100 * sum(_below(c, 0.20, strict) for c in cvs) / n}
