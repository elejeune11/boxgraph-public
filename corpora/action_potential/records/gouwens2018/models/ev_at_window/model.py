def run(inputs, settings):
    pts = sorted(zip(inputs["EV"]["x"], inputs["EV"]["y"]))
    w = inputs["W"]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= w <= x1:
            v = y0 + (y1 - y0) * (w - x0) / (x1 - x0)
            return {"EV_cell": {"x": [1.0], "y": [v]}}
    raise ValueError("window outside the read curve")
