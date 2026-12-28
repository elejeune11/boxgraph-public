# Eqs. 1 and 2 point by point, at the potentials of `at`. Where h_oo or tau_h has no point at one of them
# (a point hidden in the figure) it is taken by linear interpolation between its neighbours.


def _at(curve, x):
    pts = sorted(zip(curve["x"], curve["y"]))
    if not pts[0][0] - 1e-9 <= x <= pts[-1][0] + 1e-9:
        raise ValueError(f"no value at {x} mV")
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x <= x1 + 1e-9:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return pts[-1][1]


def run(inputs, settings):
    xs = list(inputs["at"]["x"])
    h = [_at(inputs["h"], x) for x in xs]
    t = [_at(inputs["tau"], x) for x in xs]
    return {"alpha": {"x": xs, "y": [a / b for a, b in zip(h, t)]},
            "beta": {"x": xs, "y": [(1.0 - a) / b for a, b in zip(h, t)]}}
