# Row-by-row sum of two count columns on the same rows.
def run(inputs, settings):
    a, b = inputs["a"], inputs["b"]
    bmap = dict(zip(b["x"], b["y"]))
    xs = [x for x in a["x"] if x in bmap]
    amap = dict(zip(a["x"], a["y"]))
    return {"total": {"x": xs, "y": [amap[x] + bmap[x] for x in xs]}}
