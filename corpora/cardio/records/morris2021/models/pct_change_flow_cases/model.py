def _pair(*curves):
    """Values of several curves at the x values they share (case numbers), in x order."""
    maps = [dict(zip(c["x"], c["y"])) for c in curves]
    xs = sorted(set.intersection(*(set(m) for m in maps)))
    return xs, [[m[x] for x in xs] for m in maps]


# Applies the defining equation of model cfr case by case (same x = case number).
def run(inputs, settings):
    xs, cols = _pair(inputs["Q_bl"], inputs["Q_hyp"])
    ys = [100.0 * (Q_hyp - Q_bl) / Q_bl for Q_bl, Q_hyp in zip(*cols)]
    return {"pct": {"x": xs, "y": ys}}
