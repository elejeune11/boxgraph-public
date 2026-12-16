# The largest (outward) value of a sampled gating-current record and the time, after the
# window opens, of the point where it is reached.
def run(inputs, settings):
    pts = [(x, y) for x, y in zip(inputs["I"]["x"], inputs["I"]["y"]) if y is not None]
    if not pts:
        raise ValueError("empty curve")
    x, y = max(pts, key=lambda p: p[1])
    return {"I_peak": y, "t_peak": x}
