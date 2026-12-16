def _pair(*curves):
    """Values of several curves at the x values they share (case numbers), in x order."""
    maps = [dict(zip(c["x"], c["y"])) for c in curves]
    xs = sorted(set.intersection(*(set(m) for m in maps)))
    return xs, [[m[x] for x in xs] for m in maps]


# The same equation as cfr_pd, fed with the printed gradients (Pa - Pd) instead of Pa and Pd, which are
# rounded to 0.1 mmHg and so leave a small gradient uncertain by several percent.
def run(inputs, settings):
    xs, (h, b) = _pair(inputs["dP_hyp"], inputs["dP_bl"])
    return {"CFR_PD": {"x": xs, "y": [(p / q) ** 0.5 for p, q in zip(h, b)]}}
