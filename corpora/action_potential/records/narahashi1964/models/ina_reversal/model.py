# ENa: where the peak sodium current, plotted against EM, crosses zero (inward negative).
# Interpolated between the points on either side of the first crossing from inward to outward;
# without a crossing, extrapolated along the line through the two points of highest EM.


def run(inputs, settings):
    pts = sorted(zip(inputs["INa"]["x"], inputs["INa"]["y"]))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if y0 < 0 <= y1:
            return {"ENa": x0 + (0 - y0) * (x1 - x0) / (y1 - y0)}
    (x0, y0), (x1, y1) = pts[-2], pts[-1]
    return {"ENa": x1 - y1 * (x1 - x0) / (y1 - y0)}
