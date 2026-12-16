"""Reading of a horizontal mark drawn as two thin parallel lines (Fig. 8, p. 12).

Calibration as in _fig.py (blue axes and ticks matched to the printed labels). In the column of
each x, the runs of black ink within `window` (axis units) of the seed value are found; the mark
must show exactly two runs there (the pair of lines). The value is the midpoint of the pair, and
the 95% interval runs from the upper line's centre to the lower line's centre, widened by half a
line width, the calibration misfit and 1 px, since the figure does not say which of the two (or
their middle) stands for the condition.
"""
import importlib.util
from pathlib import Path


def _load(name):
    spec = importlib.util.spec_from_file_location("hutchinson2013_" + name.strip("_"), Path(__file__).with_name(name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def read_mark(image, at, spec, seed_y, window=0.08):
    F = _load("_fig")
    cal = F.calibrate(image, spec)
    X, Y = cal["x"], cal["y"]
    mask = F.curve_mask(image, spec, cal["axes"])
    lo_px, hi_px = sorted((Y.px(seed_y + window), Y.px(seed_y - window)))
    out = []
    for x in at:
        c = int(round(X.px(x)))
        runs = [(a, b) for a, b in F._runs(mask[:, c]) if lo_px <= (a + b - 1) / 2 <= hi_px]
        if len(runs) != 2:
            out.append({"x": x, "y": None, "note": f"{len(runs)} runs of ink near the mark, not a pair"})
            continue
        (a1, b1), (a2, b2) = sorted(runs)
        c1, c2 = (a1 + b1 - 1) / 2, (a2 + b2 - 1) / 2
        half = max(b1 - a1, b2 - a2) / 2
        top, bot = c1 - half - Y.misfit - 1, c2 + half + Y.misfit + 1
        mid = (c1 + c2) / 2
        out.append({"x": x, "y": float(Y.val(mid)), "lo": float(min(Y.val(top), Y.val(bot))),
                    "hi": float(max(Y.val(top), Y.val(bot))), "px": [c, mid],
                    "px_lo": float(top), "px_hi": float(bot),
                    "note": f"pair of lines at {Y.val(c1):.3f} and {Y.val(c2):.3f}; calibration misfit {Y.misfit:.1f} px"})
    return out
