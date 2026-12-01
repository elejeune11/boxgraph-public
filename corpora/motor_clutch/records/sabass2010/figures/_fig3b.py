"""Fig. 3(b) (p. 8) at 800 dpi: the state diagram, xi* at the border of the 'jump' regime
against log10 k+*.

x: the interior ticks labelled "-0.5" to "3.5" every 0.5 and the right frame edge "4" (the left
frame is not labelled); the x axis is printed as log10 k+*, so it is a log10 axis of k+*.
y: the interior ticks "0.01" to "0.08", the bottom frame "0" and the top frame "0.09"; linear.
All ticks are of one length. Colours as drawn: blue (60, 75, 167) dashed, N = 50; green
(87, 192, 53) solid, N = 25 (caption). The blue words '"jump"' and '"continuous"' are in the
curve's colour; the blue curve is therefore followed from left to right: in each window the group
nearest the straight-line extrapolation of the previous two readings (or the only group, at the
first position) is taken.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_hd", os.path.join(os.path.dirname(__file__), "_hd.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

BLUE, GREEN = (60, 75, 167), (87, 192, 53)


def setup(img):
    fr = H.frame(img)
    xax = H.calibrate(img, fr, "x", [-0.5 + 0.5 * k for k in range(9)], scale="log10")
    xax = H.Axis([(xax.pixel(10 ** (-0.5 + 0.5 * k)), -0.5 + 0.5 * k) for k in range(9)] + [(fr["right"], 4.0)], "log10")
    yax = H.calibrate(img, fr, "y", [0.01 * k for k in range(1, 9)], edges=(0.0, 0.09))
    inside = (fr["left_in"] + 3, fr["top_in"] + 3, fr["right_in"] - 3, fr["bottom_in"] - 1)
    return fr, xax, yax, inside


def curve(image, at, rgb):
    fr, xax, yax, inside = setup(image)
    seen = []  # (column, row) of the readings so far

    def pick(gs, c):
        if not seen:
            if len(gs) != 1:
                return None
            g = gs[0]
        else:
            if len(seen) == 1:
                guess = seen[-1][1]
            else:  # straight-line extrapolation from the last two readings
                (c1, r1), (c2, r2) = seen[-2], seen[-1]
                guess = r2 + (r2 - r1) * (c - c2) / (c2 - c1)
            g = min(gs, key=lambda g: abs(sum(q[1] for q in g) / len(g) - guess))
        seen.append((c, sum(q[1] for q in g) / len(g)))
        return g

    return H.read_line(image, sorted(at), xax, yax, inside, H.cmask(image, rgb), pick, half=16, min_px=20,
                       note="curve pixels of this colour; the group nearest the extrapolation of the previous readings")
