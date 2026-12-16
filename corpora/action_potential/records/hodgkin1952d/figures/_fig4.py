"""Fig. 4 (p. 12): alpha_n (open markers) and beta_n (filled markers) against V, with the
smooth curves of eqns. (12) and (13). x ticks -110 ... 50 mV point up from the x axis; y ticks
0.1 ... 1.0 msec^-1 point right from the left axis, 0 on the x axis line. The legend block
(symbols for axons 15-26) and the curve labels alpha_n, beta_n are excluded by boxes found by
eye on the rendered crop (they are lettering, not data). See _hh.py for the method."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_hh", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_hh.py"))
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)

XL = [-110, -100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10, 20, 30, 40, 50]
YL = [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
EXCLUDE = [(2200, 0, 2950, 860),     # legend
           (1080, 680, 1200, 790),   # label alpha_n
           (3040, 1520, 3160, 1650)]  # label beta_n


def setup(image):
    cal = H.calibrate(image, XL, YL, x_side="above", y_side="right", tick=(20, 90), y_zero_on_axis=True)
    mask = H.plot_mask(cal, exclude=EXCLUDE)
    blobs, lab = H.markers(cal, mask, radius=9, min_area=700, open_max=0.9)
    return cal, mask, blobs, lab


def points(image, kind):
    cal, mask, blobs, lab = setup(image)
    out = []
    for b in blobs:
        if b["merged"] and b["open"]:
            # an overlap of open and filled markers where the two curves cross: left out
            continue
        if (kind == "open") == b["open"]:
            out += H.point_readings(cal, [b])
    return sorted(out, key=lambda r: r["x"])


_r = importlib.util.spec_from_file_location("_r", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_r.py"))
Rr = importlib.util.module_from_spec(_r)
_r.loader.exec_module(Rr)


def curve_dp(image, at, segments):
    """The smooth curve followed by _r.trace_both from a seed on it, markers erased first, and
    read by _r.smooth_read. `segments`: (x_seed, y_seed, x_lo, x_hi) stretches, each followed
    from its own seed (a seed on each side of a crossing with the other curve); a position is
    read from the first stretch that covers it. (The column-by-column tracer of curve() below
    lost the line at the first marker.)"""
    cal, mask, blobs, lab = setup(image)
    line = H.erase(mask, lab, blobs, grow=4)
    out = []
    for a in at:
        xv = float(a)
        for xs, ys, lo, hi in segments:
            if lo <= xv <= hi:
                path, lh = Rr.trace_both(cal, line, xs, ys, lo, hi)
                out += Rr.smooth_read(cal, path, lh, [xv])
                break
        else:
            out.append({"x": xv, "y": None, "note": "outside the followed stretches"})
    return out


def curve(image, at, seed_xy):
    cal, mask, blobs, lab = setup(image)
    line = H.erase(mask, lab, blobs, grow=4)
    seed = (cal.x.to_pixel(seed_xy[0]), cal.y.to_pixel(seed_xy[1]))
    return H.curve_readings(cal, line, [float(a) for a in at], seed)
