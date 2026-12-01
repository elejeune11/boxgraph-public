# The mean of a lifetime distribution is the area under its survival curve, <t> = int_0^inf S(t) dt.
# Trapezoid rule over the given points, starting from S(0) = 1; nothing is added beyond the last point
# (a curve that stops above zero gives a lower bound).


def run(inputs, settings):
    pts = sorted(zip(inputs["S"]["x"], inputs["S"]["y"]))
    xs = [0.0] + [p[0] for p in pts if p[0] > 0]
    ys = [1.0] + [p[1] for p in pts if p[0] > 0]
    area = sum((xs[i + 1] - xs[i]) * (ys[i + 1] + ys[i]) / 2 for i in range(len(xs) - 1))
    return {"tau": area}
