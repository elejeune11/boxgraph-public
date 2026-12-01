"""Fig. 2(c) (p. 7) at 800 dpi: <v>* at maximal friction against log10 xi*.

x: the interior major ticks labelled "-2", "-1", "0"; the x axis is
printed as log10 xi*, so it is a log10 axis of xi*. y: the bottom frame "0" and the interior
major ticks "25", "50", "75", "100"; linear.
Colours as drawn: magenta (172, 63, 166) N = 50 (dashed), brown (146, 45, 29) N = 10 (solid);
squares k+* = 10, asterisks k+* = 1 (legend); black dashed the two mean-field 'approx.' lines.
Squares survive an opening by a disk of radius 8 px, asterisks (about 20 px across, strokes
4 px) one of radius 4 px; the 5 px lines survive neither. The legend box (top right) is found as
the near-black rectangle inside the frame and painted out.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_hd", os.path.join(os.path.dirname(__file__), "_hd.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

MAGENTA, BROWN = (172, 63, 166), (146, 45, 29)
X_LABELS, X_EDGES, Y_LABELS, Y_EDGES = [-2.0, -1.0, 0.0], None, [25.0, 50.0, 75.0, 100.0], None


def legend_box(img, fr):
    d = H.black(img)
    W = fr["right_in"] - fr["left_in"]
    rows = []
    for r in range(fr["top_in"] + 8, fr["bottom_in"] - 8):
        for a, b in H.runs(d[r, fr["left_in"] + 8:fr["right_in"] - 8]):
            if b - a + 1 >= 0.15 * W:
                rows.append((r, fr["left_in"] + 8 + a, fr["left_in"] + 8 + b))
    if not rows:
        return None
    return (min(q[1] for q in rows), min(q[0] for q in rows), max(q[2] for q in rows), max(q[0] for q in rows))


def setup(img):
    fr = H.frame(img)
    # x on the three interior major ticks only: the right frame sits 1.6 px off where their
    # spacing puts "1", so it is not used
    xax = H.calibrate(img, fr, "x", X_LABELS, scale="log10")
    yax = H.calibrate(img, fr, "y", Y_LABELS)
    yax = H.Axis([(yax.pixel(v), v) for v in Y_LABELS] + [(fr["bottom"], 0.0)])
    inside = (fr["left_in"] + 3, fr["top_in"] + 3, fr["right_in"] - 2, fr["bottom_in"] - 2)
    return fr, xax, yax, inside


def masked(img, fr):
    lg = legend_box(img, fr)
    im = img.copy()
    if lg:
        im[lg[1] - 4:lg[3] + 5, lg[0] - 4:lg[2] + 5] = 255
    return im


def sim(image, at, rgb, kind):
    fr, xax, yax, inside = setup(image)
    im = masked(image, fr)
    c0, r0, c1, r1 = inside
    wide = (c0 - 20, r0, c1 + 20, r1 + 20)  # markers on the frame are drawn across it
    if kind == "star":
        return H.read_stars(im, xax, yax, wide, rgb)
    return H.read_markers(im, at, xax, yax, wide, rgb, kind, big_r=8, small_r=4, shape="square")


def approx(image, at, which):
    """which: 'upper' (k+* = 10) or 'lower' (k+* = 1) of the two black dashed lines."""
    fr, xax, yax, inside = setup(image)
    im = masked(image, fr)
    c0, r0, c1, r1 = inside
    box = (c0 + 22, r0 + 22, c1 - 22, r1 - 22)
    # the two lines are told apart by a row between them: the middle of the y range 0-25
    mid = yax.pixel(12.5)
    if which == "upper":
        pick = lambda gs, c: next((g for g in gs if sum(q[1] for q in g) / len(g) < mid), None)
    else:
        pick = lambda gs, c: next((g for g in reversed(gs) if sum(q[1] for q in g) / len(g) > mid), None)
    # the coloured simulation lines run over the dashes and may cover part of their width
    # (about 10 px): half of it is added to the interval
    return H.read_line(im, at, xax, yax, box, H.black(im), pick, half=18, extra=5.0,
                       note=f"near-black dashes, the {which} of the groups in the window; +5 px for partial cover")
