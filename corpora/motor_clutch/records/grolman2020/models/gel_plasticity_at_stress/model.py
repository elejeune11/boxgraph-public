# The plasticity of the gel at Fig. 5B position `pos`, read off its Fig. 2F curve at stress `sigma`
# (linear interpolation in stress; None outside the curve or for a gel with no Fig. 2F curve).

CURVES = {"covalent": "P_cov", "dynamic": "P_dyn", "nonbinding": "P_nb"}


def _interp(curve, s):
    pts = sorted((x, y) for x, y in zip(curve["x"], curve["y"]) if y is not None)
    if not pts or s < pts[0][0] - 1e-9 or s > pts[-1][0] + 1e-9:
        # the plotted stresses are read from the figure: allow the reading's own scatter at the ends
        near = [y for x, y in pts if abs(x - s) <= 0.5]
        return near[0] if near else None
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= s <= x1:
            return y0 if x1 == x0 else y0 + (y1 - y0) * (s - x0) / (x1 - x0)
    return pts[-1][1]


def run(inputs, settings):
    gel = settings["order"][int(round(inputs["pos"]))]
    key = CURVES.get(gel)
    if key is None:
        return {"P": None}
    return {"P": _interp(inputs[key], inputs["sigma"])}
