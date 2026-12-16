# gNa = I/(V - VNa) at each time of the printed conductance curve (I by linear interpolation
# between its read points); a time outside the read current record (during the pulse) gets
# no value. mA/mV = 1e3 mmho.
def run(inputs, settings):
    pts = sorted(zip(inputs["I"]["x"], inputs["I"]["y"]))
    d = inputs["V"] - inputs["VNa"]
    xs, ys = [], []
    for t in inputs["at"]["x"]:
        g = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= t <= x1:
                i = y0 if x1 == x0 else y0 + (t - x0) * (y1 - y0) / (x1 - x0)
                g = i / d * 1e3
                break
        xs.append(t)
        ys.append(g)
    return {"gNa": {"x": xs, "y": ys}}
