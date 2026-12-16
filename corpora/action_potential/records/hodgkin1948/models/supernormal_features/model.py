# Features of a recovery curve that the text reads off Text-fig. 2b (p. 13): the peak excitability
# above normal (per cent), the shock interval of the peak, and the interval at which the curve
# falls back to normal (100 %) after the peak. The peak is refined by a parabola through the
# highest sample and its two neighbours; the end by linear interpolation between samples.


def run(inputs, settings):
    pts = sorted(zip(inputs["E"]["x"], inputs["E"]["y"]))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    i = max(range(len(ys)), key=lambda k: ys[k])
    t_peak, e_peak = xs[i], ys[i]
    if 0 < i < len(ys) - 1:
        x0, x1, x2 = xs[i - 1], xs[i], xs[i + 1]
        y0, y1, y2 = ys[i - 1], ys[i], ys[i + 1]
        den = (x0 - x1) * (x0 - x2) * (x1 - x2)
        a = (x2 * (y1 - y0) + x1 * (y0 - y2) + x0 * (y2 - y1)) / den
        b = (x2 ** 2 * (y0 - y1) + x1 ** 2 * (y2 - y0) + x0 ** 2 * (y1 - y2)) / den
        c = (x1 * x2 * (x1 - x2) * y0 + x2 * x0 * (x2 - x0) * y1 + x0 * x1 * (x0 - x1) * y2) / den
        if a < 0:
            t_peak = -b / (2 * a)
            e_peak = c - b * b / (4 * a)
    t_end = None
    for k in range(i, len(xs) - 1):
        if ys[k] >= 100.0 > ys[k + 1]:
            t_end = xs[k] + (ys[k] - 100.0) * (xs[k + 1] - xs[k]) / (ys[k] - ys[k + 1])
            break
    if t_end is None:
        raise ValueError("the curve does not fall back to normal after its peak")
    return {"increase": e_peak - 100.0, "t_peak": t_peak, "t_end": t_end}
