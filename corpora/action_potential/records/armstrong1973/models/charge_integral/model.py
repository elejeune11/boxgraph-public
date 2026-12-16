# Trapezoid area under a sampled current-density record: pA/um^2 * ms = 1e-15 C/um^2,
# counted in electronic charges (1.602176634e-19 C each).
E_CHARGE = 1.602176634e-19


def run(inputs, settings):
    pts = sorted((x, y) for x, y in zip(inputs["I"]["x"], inputs["I"]["y"]) if y is not None)
    if len(pts) < 2:
        raise ValueError("too few points")
    area = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        area += 0.5 * (y0 + y1) * (x1 - x0)
    return {"Q": area * 1e-15 / E_CHARGE}
