def _pair(*curves):
    """Values of several curves at the x values they share (case numbers), in x order."""
    maps = [dict(zip(c["x"], c["y"])) for c in curves]
    xs = sorted(set.intersection(*(set(m) for m in maps)))
    return xs, [[m[x] for x in xs] for m in maps]


# Applies the defining equation of model pct_change_sr case by case (same x = case number).
def run(inputs, settings):
    xs, cols = _pair(inputs["SR_bl"], inputs["SR_hyp"])
    ys = [100.0 * (SR_hyp - SR_bl) / SR_bl for SR_bl, SR_hyp in zip(*cols)]
    return {"pct": {"x": xs, "y": ys}}
