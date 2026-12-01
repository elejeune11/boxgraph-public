"""Fig. 5B (PDF p. 6): spreading speed (um/hr, linear, 50-450) against plasticity
(irreversible / total creep, log axis 0.1-0.8).  Red: the KMC simulation, drawn as a
thick band of translucent markers.  Black: four measured points with x and y error bars.

Everything is found in the image: the axes (the longest dark column and row), the
tick marks on them, the red band, the black squares and their bars.  The only
numbers typed in are the printed tick labels matched to the ticks.

The page is a scan; the crop is read at the record's 110 dpi (the scan carries no
finer detail), so one pixel is ~2.4 um/hr and ~0.0048 decades of plasticity.
"""
import numpy as np
from scipy import ndimage

Y_LABELS = [50, 100, 150, 200, 250, 300, 350, 400, 450]  # printed, bottom to top
# x: the printed labels 0.1, 0.2, ..., 0.8 under the eight major ticks


def _gray(image):
    return image.astype(float).mean(axis=2)


def axes(image):
    g = _gray(image)
    dark = g < 110
    col = int(np.argmax(dark.sum(axis=0)))          # y axis
    row = int(np.argmax(dark.sum(axis=1)))          # x axis
    return col, row


def _groups(idx):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def _runs(idx):
    """Group sorted integer positions into runs; return the centre of each run."""
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= 1:
            out[-1].append(i)
        else:
            out.append([i])
    return [float(np.mean(r)) for r in out]


def calibrate(image):
    g = _gray(image)
    col, row = axes(image)
    # y ticks: major ticks reach three pixels left of the axis, minor ones only one or two
    w = 255.0 - g[:, col - 3]
    tick = w > 55
    rr = np.nonzero(tick[: row + 3])[0].tolist()
    rows = []
    for grp in _groups(rr):
        rows.append(float(np.average(grp, weights=w[grp])))
    rows = sorted(rows)
    # the major ticks, top to bottom, are the printed labels 450 ... 50
    pairs = []
    if len(rows) == len(Y_LABELS):
        pairs = list(zip(rows, Y_LABELS[::-1]))
    pr = np.array([p[0] for p in pairs]); pl = np.array([p[1] for p in pairs], float)
    ay, by = np.polyfit(pr, pl, 1)
    ymis = float(np.max(np.abs(ay * pr + by - pl)))
    # x ticks: major ticks reach three pixels below the axis line, minor ones one or two
    wx = 255.0 - g[row + 3, :]
    cc = [c for c in np.nonzero(wx > 55)[0].tolist() if c > col + 5]
    xt = sorted(float(np.average(grp, weights=wx[grp])) for grp in _groups(cc))
    xpairs = []
    if len(xt) == 8:      # 0.1, 0.2, ..., 0.8
        xpairs = [(c, np.log10(0.1 * (k + 1))) for k, c in enumerate(xt)]
    xc = np.array([p[0] for p in xpairs]); xl = np.array([p[1] for p in xpairs])
    ax, bx = np.polyfit(xc, xl, 1)
    xmis = float(np.max(np.abs(ax * xc + bx - xl)))
    return dict(col=col, row=row, ay=ay, by=by, ymis=ymis, ax=ax, bx=bx, xmis=xmis,
                nyt=len(pairs), nxt=len(xpairs))


def y_of(cal, r):
    return cal["ay"] * r + cal["by"]


def x_of(cal, c):
    return 10 ** (cal["ax"] * c + cal["bx"])


def c_of(cal, x):
    return (np.log10(x) - cal["bx"]) / cal["ax"]


def red_band(image, cal):
    im = image.astype(float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    red = (r > 170) & (r - g > 40) & (r - b > 40)
    red[:, : cal["col"] + 2] = False
    red[cal["row"] - 1:, :] = False
    lab, n = ndimage.label(red, structure=np.ones((3, 3)))
    sizes = ndimage.sum(red, lab, range(1, n + 1))
    keep = np.zeros_like(red)
    if n == 0:
        return keep
    # the band is the largest red component; pieces of it cut by the black points lie within a few
    # pixels of it, while the letters of "KMC simulation" lie well below it
    keep = lab == (int(np.argmax(sizes)) + 1)
    changed = True
    while changed:
        changed = False
        near = ndimage.binary_dilation(keep, iterations=4)
        for i in range(1, n + 1):
            if sizes[i - 1] >= 10 and not keep[lab == i].any() and near[lab == i].any():
                keep |= lab == i
                changed = True
    return keep


def read_curve(image, at):
    cal = calibrate(image)
    band = red_band(image, cal)
    upp = abs(cal["ay"])  # um/hr per pixel
    out = []
    for x in at:
        c = c_of(cal, float(x))
        c0 = int(round(c))
        cols = [cc for cc in (c0 - 1, c0, c0 + 1) if 0 <= cc < band.shape[1]]
        rr = np.concatenate([np.nonzero(band[:, cc])[0] for cc in cols]) if cols else np.array([])
        if rr.size == 0:
            out.append({"x": float(x), "y": None, "note": "no red band at this x"})
            continue
        top, bot = int(rr.min()), int(rr.max())
        centre = 0.5 * (top + bot)
        # where a black point or bar lies on the band, the band may continue behind it: extend
        # the band through adjacent black pixels and let the interval cover both centres
        g = _gray(image)
        t2, b2 = top, bot
        while t2 - 1 >= 0 and any(g[t2 - 1, cc] < 120 or band[t2 - 1, cc] for cc in cols):
            t2 -= 1
        while b2 + 1 < cal["row"] - 1 and any(g[b2 + 1, cc] < 120 or band[b2 + 1, cc] for cc in cols):
            b2 += 1
        y = y_of(cal, centre)
        # 95%: the centre of a band ~(bot-top) px thick is placed to about a quarter of its
        # thickness (at least 2 px), plus the axis misfit
        half = max(2.0, 0.25 * (bot - top)) * upp + cal["ymis"]
        ys = [y, y_of(cal, 0.5 * (t2 + b2))]
        lo, hi = min(ys) - half, max(ys) + half
        note = f"red band rows {top}-{bot}"
        if (t2, b2) != (top, bot):
            note += f"; partly behind a black mark (rows {t2}-{b2}), interval widened"
        out.append({"x": float(x), "y": float(y), "lo": float(lo), "hi": float(hi),
                    "px": [float(c), float(centre)],
                    "note": note + f"; y ticks matched {cal['nyt']}, x ticks {cal['nxt']}"})
    return out


def read_plasticity(image, keep=(0, 2, 3)):
    """The plasticity (x) of the measured points, as values indexed by their position from the left
    (0, 1, 2, 3), with the horizontal error bar as the bar.  `keep`: which positions to return."""
    cal = calibrate(image)
    pts = read_points(image)
    out = []
    for k, p in enumerate(sorted(pts, key=lambda d: d["x"])):
        if k not in keep:
            continue
        c, r = p["px"]
        x = p["x"]
        dx = abs(x_of(cal, c + 1.5) - x) + abs(x_of(cal, c + cal["xmis"] / max(abs(cal["ax"]), 1e-9)) - x)
        xl, xr = p["_xl"], p["_xr"]
        dl = abs(x_of(cal, p["_cl"] - 1.5) - xl)
        dr = abs(x_of(cal, p["_cr"] + 1.5) - xr)
        out.append({"x": float(k), "y": float(x), "lo": float(x - dx), "hi": float(x + dx),
                    "bar_lo": float(xl), "bar_hi": float(xr),
                    "bar_lo_outer": float(xl - dl), "bar_hi_outer": float(xr + dr),
                    "px": [float(c), float(r)],
                    "note": f"point {k} from the left; plasticity from the square's centre column, "
                            f"bar from the ends of its horizontal error bar"})
    return out


def read_points(image):
    cal = calibrate(image)
    g = _gray(image)
    dark = g < 90
    dark[:, : cal["col"] + 3] = False
    dark[cal["row"] - 2:, :] = False
    core = ndimage.binary_opening(dark, structure=np.ones((3, 3)))
    lab, n = ndimage.label(core)
    upp = abs(cal["ay"])
    pts = []
    for sl in ndimage.find_objects(lab):
        h = sl[0].stop - sl[0].start; w = sl[1].stop - sl[1].start
        if not (3 <= h <= 8 and 3 <= w <= 8):
            continue          # text strokes are thinner than 3 px; squares are 4-6 px
        r = 0.5 * (sl[0].start + sl[0].stop - 1); c = 0.5 * (sl[1].start + sl[1].stop - 1)
        pts.append((c, r, sl))
    # drop blobs that belong to the "Experimental result" text: text letters sit to the right of
    # every point, on one row; squares have a vertical bar through them
    out = []
    imf = image.astype(float)
    # grey ink, not the red band; where the band lies over a bar, the bar still shows as dark
    bar = ((g < 150) & ((imf.max(axis=2) - imf.min(axis=2)) < 60)) | (g < 100)
    redish = (imf[..., 0] > 150) & (imf[..., 0] - imf[..., 1] > 40)

    def walk(line, red, k, step):
        """Follow a bar along a line of pixels from index k; cross up to 12 px of the red band
        drawn over it when grey ink resumes beyond."""
        n = len(line)
        while True:
            j = k + step
            if 0 <= j < n and line[j]:
                k = j
                continue
            m, jump = j, None
            while 0 <= m < n and abs(m - k) <= 12 and red[m]:
                m += step
            if 0 <= m < n and m != j and line[m]:
                jump = m
            if jump is None:
                return k
            k = jump

    for c, r, sl in sorted(pts):
        cs = [cc for cc in range(sl[1].start, sl[1].stop)]
        # vertical bar: the longest dark run through the square along any of its columns
        up = dn = 0
        for cc in cs:
            up = max(up, sl[0].start - walk(bar[:, cc], redish[:, cc], sl[0].start, -1))
            dn = max(dn, walk(bar[:, cc], redish[:, cc], sl[0].stop - 1, +1) - (sl[0].stop - 1))
        if up < 3 and dn < 3:
            continue          # no error bar: not a data point
        top = sl[0].start - up; bot = sl[0].stop - 1 + dn
        # horizontal bar along the square's rows
        lft = rgt = 0
        for rr in range(sl[0].start, sl[0].stop):
            lft = max(lft, sl[1].start - walk(bar[rr, :], redish[rr, :], sl[1].start, -1))
            rgt = max(rgt, walk(bar[rr, :], redish[rr, :], sl[1].stop - 1, +1) - (sl[1].stop - 1))
        xl = x_of(cal, sl[1].start - lft); xr = x_of(cal, sl[1].stop - 1 + rgt)
        y = y_of(cal, r)
        dy = 1.5 * upp + cal["ymis"]
        hi_end = y_of(cal, top); lo_end = y_of(cal, bot)
        x = x_of(cal, c)
        dx = abs(x_of(cal, c + 1.5) - x)
        out.append({"x": float(x), "y": float(y), "lo": float(y - dy), "hi": float(y + dy),
                    "bar_lo": float(lo_end), "bar_hi": float(hi_end),
                    "bar_lo_outer": float(lo_end - dy), "bar_hi_outer": float(hi_end + dy),
                    "px": [float(c), float(r)], "px_lo": float(top), "px_hi": float(bot),
                    "_xl": float(xl), "_xr": float(xr),
                    "_cl": float(sl[1].start - lft), "_cr": float(sl[1].stop - 1 + rgt),
                    "note": (f"square centre; x read to +-{dx:.3f}; horizontal bar spans x "
                             f"{xl:.3f} to {xr:.3f} (the plasticity error bar: see fig5b_plast)")})
    return out


def read_speeds(image):
    pts = read_points(image)
    return [{k: v for k, v in p.items() if not k.startswith("_")} for p in pts]
