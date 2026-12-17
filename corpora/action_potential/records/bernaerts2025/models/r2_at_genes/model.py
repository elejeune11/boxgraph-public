def run(inputs, settings):
    xs, ys = inputs["R2"]["x"], inputs["R2"]["y"]
    pts = sorted((x, y) for x, y in zip(xs, ys) if x is not None and y is not None)
    n = settings["n_genes"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= n <= x1:
            return {"R2_at": y0 if x1 == x0 else y0 + (y1 - y0) * (n - x0) / (x1 - x0)}
    return {"R2_at": None}
