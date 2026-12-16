import math


def run(inputs, settings):
    rs = dict(zip(inputs["rs"]["x"], inputs["rs"]["y"]))
    d = dict(zip(inputs["d"]["x"], inputs["d"]["y"]))
    xs = sorted(x for x in rs if x in d)
    return {"Rs": {"x": xs, "y": [rs[x] * math.pi * d[x] * inputs["L"] for x in xs]}}
