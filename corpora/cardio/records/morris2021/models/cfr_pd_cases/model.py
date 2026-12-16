def _pair(*curves):
    """Values of several curves at the x values they share (case numbers), in x order."""
    maps = [dict(zip(c["x"], c["y"])) for c in curves]
    xs = sorted(set.intersection(*(set(m) for m in maps)))
    return xs, [[m[x] for x in xs] for m in maps]


# Applies the defining equation of model cfr_pd case by case (same x = case number).
def run(inputs, settings):
    xs, cols = _pair(inputs["Pa_hyp"], inputs["Pd_hyp"], inputs["Pa_bl"], inputs["Pd_bl"])
    ys = [((Pa_hyp - Pd_hyp) / (Pa_bl - Pd_bl)) ** 0.5 for Pa_hyp, Pd_hyp, Pa_bl, Pd_bl in zip(*cols)]
    return {"CFR_PD": {"x": xs, "y": ys}}
