# Reads the marker positions of a released MATLAB figure, exported as SVG by Batik (the folder
# high_quality_images/ of the code, under $BOXGRAPH_SOURCE). Our own code; nothing of the release is copied.
#
# In these files every series of markers is one <g transform="translate(gx,gy)" ...> group whose markers
# are drawn at the group's origin, each shifted by its own transform="translate(dx,dy)" (or none: dx = dy = 0).
# A circle marker is a <circle>; the other marker shapes ('x', '^') are <path> elements. A marker's position
# in SVG pixels is (gx + dx, gy + dy). The axes are calibrated from the plot box (the white
# <path d="M x0 y1 L x1 y1 L x1 y0 L x0 y0 Z"/>) and the axis limits the plotting script sets (xlim/ylim).
import os
import re

_G = re.compile(r'<g\s+transform="translate\(([-\d.eE]+),([-\d.eE]+)\)"\s+style="([^"]*)"\s*>(.*?)</g', re.S)
_T = re.compile(r'transform="translate\(([-\d.eE]+),([-\d.eE]+)\)"')
_EL = re.compile(r"<(circle|path)\b([^>]*)>", re.S)
_BOX = re.compile(r'<path style="stroke:none;" d="M([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) L([\d.]+) ([\d.]+) Z"')


def text(name):
    with open(os.path.join(os.environ["BOXGRAPH_SOURCE"], "high_quality_images", name)) as f:
        return f.read()


def plot_box(s):
    """The first plot box: (x_left, y_bottom, x_right, y_top) in SVG pixels."""
    m = _BOX.search(s)
    if not m:
        raise ValueError("no plot box found")
    x0, y0, x1, y1, x2, y2, x3, y3 = (float(v) for v in m.groups())
    xs, ys = (x0, x1, x2, x3), (y0, y1, y2, y3)
    return min(xs), max(ys), max(xs), min(ys)


def series(s, kind="circle"):
    """Marker groups as (style, [(px, py), ...]), in file order, for groups whose markers are of `kind`."""
    out = []
    for m in _G.finditer(s):
        gx, gy, style, body = float(m.group(1)), float(m.group(2)), m.group(3), m.group(4)
        els = [(k, a) for k, a in _EL.findall(body)]
        if not els or any(k != kind for k, _ in els):
            continue
        pts = []
        for _, attrs in els:
            t = _T.search(attrs)
            dx, dy = (float(t.group(1)), float(t.group(2))) if t else (0.0, 0.0)
            pts.append((gx + dx, gy + dy))
        out.append((style, pts))
    return out


def to_data(pts, box, xlim, ylim):
    xl, yb, xr, yt = box
    return [(xlim[0] + (px - xl) / (xr - xl) * (xlim[1] - xlim[0]),
             ylim[0] + (yb - py) / (yb - yt) * (ylim[1] - ylim[0])) for px, py in pts]
