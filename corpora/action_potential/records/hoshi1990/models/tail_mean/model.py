# Mean of a positive duration = area under its tail (survival) distribution. A tail
# distribution is 1 at t = 0 by definition; the area is taken by the trapezoid rule over the
# given points from (0, 1), and the tail beyond the last point is left out.


def run(inputs, settings):
    pts = sorted(zip(inputs["S"]["x"], inputs["S"]["y"]))
    xs = [0.0] + [p[0] for p in pts]
    ys = [1.0] + [p[1] for p in pts]
    area = sum((xs[i + 1] - xs[i]) * (ys[i + 1] + ys[i]) / 2 for i in range(len(xs) - 1))
    return {"mean": area}
