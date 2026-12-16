def _pair(*curves):
    """Values of several curves at the x values they share (case numbers), in x order."""
    maps = [dict(zip(c["x"], c["y"])) for c in curves]
    xs = sorted(set.intersection(*(set(m) for m in maps)))
    return xs, [[m[x] for x in xs] for m in maps]


# Applies the defining equation of model mvr case by case (same x = case number).
def run(inputs, settings):
    xs, cols = _pair(inputs["Pd"], inputs["Q"])
    ys = [Pd / (Q / 60.0) for Pd, Q in zip(*cols)]
    return {"MVR": {"x": xs, "y": ys}}
