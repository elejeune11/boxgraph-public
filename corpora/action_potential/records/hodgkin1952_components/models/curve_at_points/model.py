# The curve g interpolated linearly onto the times of the points `at`, in their order; a time
# outside the stretch where g was read gets no value (None).
def run(inputs, settings):
    pts = sorted(zip(inputs["g"]["x"], inputs["g"]["y"]))
    xs, ys = [], []
    for t in inputs["at"]["x"]:
        xs.append(t)
        val = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= t <= x1:
                val = y0 if x1 == x0 else y0 + (t - x0) * (y1 - y0) / (x1 - x0)
                break
        ys.append(val)
    return {"g_at": {"x": xs, "y": ys}}
