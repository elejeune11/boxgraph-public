# Location of the maximum of a curve F(V): a parabola through the largest value and its two neighbours.


def run(inputs, settings):
    pts = sorted(zip(inputs["F"]["x"], inputs["F"]["y"]))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    i = max(range(len(ys)), key=lambda k: ys[k])
    if i == 0 or i == len(ys) - 1:
        return {"V_peak": xs[i]}
    x0, x1, x2 = xs[i - 1], xs[i], xs[i + 1]
    y0, y1, y2 = ys[i - 1], ys[i], ys[i + 1]
    den = (x0 - x1) * (x0 - x2) * (x1 - x2)
    a = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / den
    b = (x2 * x2 * (y0 - y1) + x1 * x1 * (y2 - y0) + x0 * x0 * (y1 - y2)) / den
    if a >= 0:
        return {"V_peak": x1}
    return {"V_peak": -b / (2 * a)}
