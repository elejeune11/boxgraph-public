"""Fig. 2 (p. 3), main panel: calibration and the colours of its curves and markers.

x axis: major ticks labelled 10, 20, 30, 40 (the first four long strokes; the fifth, at 50,
is unlabelled); y axis: major ticks labelled 0.1, 0.2, 0.3, 0.4 from the bottom.
Colours, from the crop's colour histogram: the blue of Eq. 6 and the simulation dots, the
red (purple-red) of Eq. 2; the standard deviations are black squares.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sens2013_sens", os.path.join(os.path.dirname(__file__), "_sens.py"))
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

BLUE = (56, 56, 152)
RED = (152, 56, 120)
DOT_RADIUS = 11       # px at 1200 dpi: the dots are ~37 px across, the lines ~6 px thick


def setup(img):
    return S.calibrate(img, [10.0, 20.0, 30.0, 40.0], [0.1, 0.2, 0.3, 0.4])


def curve(img, at, rgb, start_x, note):
    """A curve of colour rgb, traced from its topmost run at x = start_x. Columns where a dot
    sits on the line are flagged by the trace (the run is too thick) and not used."""
    ax, xax, yax = setup(img)
    m = S.color_mask(img, rgb, 50.0)
    rmin, rmax = int(ax["ytop"]), int(ax["row_top"]) - 2
    cmin, cmax = int(ax["col_right"]) + 3, int(ax["xmax"])
    c0 = int(round(xax.pixel(start_x)))
    runs = S.column_runs(m, c0, rmin, rmax)
    r0 = runs[0][0]
    path = S.trace(m, c0, r0, cmin, cmax, rmin, rmax)
    return S.read_path(path, xax, yax, at, note)


def _marks(img, kind):
    """Filled markers: everything drawn (black, blue or red) is opened with a disk, which
    removes the thin lines, the axis and the lettering but keeps the dots and squares whole
    even where a line of another colour crosses them. A marker is a compact blob; a dot is
    mostly blue, a square mostly black."""
    blue = S.color_mask(img, BLUE, 50.0)
    d = S.dark(img)
    m = S.opened(blue | d | S.color_mask(img, RED, 50.0), DOT_RADIUS)
    out = []
    for b in S.blobs(m):
        if not (900 <= b["area"] <= 2500 and 0.8 < b["w"] / b["h"] < 1.25):
            continue
        sl = (slice(b["rmin"], b["rmax"] + 1), slice(b["cmin"], b["cmax"] + 1))
        inside = m[sl]
        fb = float(blue[sl][inside].mean())
        fd = float(d[sl][inside].mean())
        if (kind == "dot" and fb > 0.5) or (kind == "square" and fd > 0.5):
            out.append(b)
    return sorted(out, key=lambda b: b["c"])


def dots(img):
    ax, xax, yax = setup(img)
    return [S.marker_reading(b, xax, yax, "blue dot (simulation mean); lines crossing it removed by an opening")
            for b in _marks(img, "dot")]


def _split_pair(img, b, side):
    """Two squares overlapping on a diagonal (lower-left and upper-right), merged in one blob:
    each is placed by the edges it shows. The upper square by its top edge and its right edge;
    the lower square by its bottom edge and by its right edge, found in the rows below the
    upper square (its left edge lies under the curves)."""
    d = S.dark(img)
    h = side / 2.0
    upper = dict(b, r=b["rmin"] + h, c=b["cmax"] + 1 - h, w=side, h=side, area=side * side)
    rows = range(b["rmin"] + side + 2, b["rmax"] - 1)
    right = max(int(S.np.nonzero(d[r, b["cmin"]:b["cmax"] + 1])[0].max()) for r in rows) + b["cmin"]
    lower = dict(b, r=b["rmax"] + 1 - h, c=right + 1 - h, w=side, h=side, area=side * side)
    return [lower, upper]


def squares(img):
    ax, xax, yax = setup(img)
    marks = _marks(img, "square")
    singles = [b for b in marks if b["area"] < 1.5 * 1300]
    side = int(round(S.np.median([b["w"] for b in singles])))
    out = []
    for b in marks:
        if b in singles:
            out.append(S.marker_reading(b, xax, yax, "black square (simulation standard deviation)"))
        else:
            for q in _split_pair(img, b, side):
                out.append(S.marker_reading(q, xax, yax, f"black square (simulation standard deviation); "
                                            f"overlaps its neighbour: placed by its visible edges and the "
                                            f"side ({side} px) of the free squares"))
    return sorted(out, key=lambda r: r["x"])
