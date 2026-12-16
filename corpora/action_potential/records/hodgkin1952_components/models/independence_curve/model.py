# Fig. 7 legend: B and C derived from A by the independence principle, with sodium currents
# measured from line D: I_test = I_D + r (I_A - I_D), r = (c e - 1)/(e - 1), e = exp((V - VNa)/RTF).
# A and D are interpolated linearly onto the V positions of the curve Iat; a position outside
# the stretch where both were read gets no value (None).
import math


def _interp(pts, x):
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        if x0 <= x <= x1:
            return y0 + (x - x0) * (y1 - y0) / (x1 - x0) if x1 != x0 else y0
    for xx, yy in pts:
        if xx == x:
            return yy
    raise ValueError("V outside the curve")


def run(inputs, settings):
    A = sorted(zip(inputs["IA"]["x"], inputs["IA"]["y"]))
    D = sorted(zip(inputs["ID"]["x"], inputs["ID"]["y"]))
    xs, ys = [], []
    lo = max(A[0][0], D[0][0])
    hi = min(A[-1][0], D[-1][0])
    for v in inputs["Iat"]["x"]:  # in the order of Iat, to be compared point by point
        xs.append(v)
        if not (lo <= v <= hi):  # outside the read stretch of A or D: no value
            ys.append(None)
            continue
        e = math.exp((v - inputs["VNa"]) / inputs["RTF"])
        r = (inputs["c"] * e - 1.0) / (e - 1.0)
        ia, idd = _interp(A, v), _interp(D, v)
        ys.append(idd + r * (ia - idd))
    return {"I": {"x": xs, "y": ys}}
