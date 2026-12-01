"""Mean lifetime of a bond that dissociates from two states: w_a tau_a + w_b tau_b, at each force of `grid`.

The four curves are read from different panels at the same force bins; each grid force takes the point of
each curve nearest to it within `match_pN`. With any of the four missing there, the value is None (not read).
A state whose fraction is zero at that force needs no off rate (it contributes nothing)."""


def _at(curve, x, tol):
    best = None
    for xi, yi in zip(curve["x"], curve["y"]):
        d = abs(xi - x)
        if d <= tol and (best is None or d < best[0]):
            best = (d, yi)
    return None if best is None else best[1]


def run(inputs, settings):
    tol = settings.get("match_pN", 0.7)
    xs, ys = [], []
    for x in inputs["grid"]["x"]:
        total = 0.0
        for w_key, t_key in (("w_a", "tau_a"), ("w_b", "tau_b")):
            w = _at(inputs[w_key], x, tol)
            t = _at(inputs[t_key], x, tol)
            if w is None:
                total = None
                break
            if t is None:
                if abs(w) < 0.02:
                    continue
                total = None
                break
            total += w * t
        xs.append(x)
        ys.append(total)
    return {"t_mean": {"x": xs, "y": ys}}
