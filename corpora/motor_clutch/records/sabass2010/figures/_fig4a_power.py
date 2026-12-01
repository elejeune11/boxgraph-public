"""Fig. 4(a) (p. 9) at 800 dpi: the dotted friction-power curves <P>/max[<P>] against log10 k+*
(F_D* = 10, N = 25).

x: the frame edges labelled "-4" and "4" and the interior major ticks "-2", "0"; a log10
axis of k+*. y: the interior major ticks "0.2" to "0.8" and the bottom frame "0"; linear (the axis
carries both <P>/max[<P>] and <v*>/max[<v*>]).
The dotted lines are short strokes about 3 px thick; the solid speed curves of the same colours
are about 12 px thick and are removed first (what survives an opening by a disk of radius 3 px,
grown by 3 px). Black dots: friction power xi* = 1; red (241, 21, 18) dots: xi* = 0.05 (legend).
The legend box is painted out. In a +-30 px window the dots of one curve are taken as one group
(gaps up to 45 px); where two groups remain, the one nearest the straight-line extrapolation of
the previous two readings is taken, positions read from left to right.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_hd", os.path.join(os.path.dirname(__file__), "_hd.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

RED = (241, 21, 18)


def setup(img):
    fr = H.frame(img)
    # the tick at "2" is covered on the bottom edge by the red speed curve and on the top edge
    # by the legend; the tick at "1" by the black curve and the legend: they are not used
    xax = H.calibrate(img, fr, "x", [-2.0, 0.0], edges=(-4.0, 4.0), scale="log10")
    yax = H.calibrate(img, fr, "y", [0.2, 0.4, 0.6, 0.8])
    yax = H.Axis([(yax.pixel(v), v) for v in (0.2, 0.4, 0.6, 0.8)] + [(fr["bottom"], 0.0)])
    # 24 px clear of the frame: the ticks (about 21 px long) are near-black strokes too
    inside = (fr["left_in"] + 24, fr["top_in"] + 24, fr["right_in"] - 24, fr["bottom_in"] - 24)
    return fr, xax, yax, inside


def curve(image, at, which):
    fr, xax, yax, inside = setup(image)
    im = image.copy()
    lg = H.legend_box(image, fr)
    if lg:
        im[lg[1] - 4:lg[3] + 5, lg[0] - 4:lg[2] + 5] = 255
    mask = H.black(im, thr=110.0) if which == "black" else H.cmask(im, RED, 90.0)
    mask = H.dots_only(mask)
    seen = []

    def pick(gs, c):
        if not seen:
            g = max(gs, key=len)
        else:
            if len(seen) == 1:
                guess = seen[-1][1]
            else:
                (c1, r1), (c2, r2) = seen[-2], seen[-1]
                guess = r2 + (r2 - r1) * (c - c2) / (c2 - c1)
            g = min(gs, key=lambda g: abs(sum(q[1] for q in g) / len(g) - guess))
        seen.append((c, sum(q[1] for q in g) / len(g)))
        return g

    return H.read_line(im, sorted(at), xax, yax, inside, mask, pick, half=30, min_px=10, gap=45,
                       note=f"{which} dots of the friction-power curve, a straight line through the dots in the window")
