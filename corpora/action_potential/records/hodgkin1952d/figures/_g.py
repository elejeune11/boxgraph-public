"""Generic reading of one panel of Hodgkin & Huxley (1952d), built on _hh.py (calibration from
the tick marks matched to the printed labels, markers by hole filling and morphological opening)
and _r.py (curve following by prediction, read through a local quadratic of the clean line).

A figure file passes a spec dict:
  XL, YL        printed tick labels, left to right and bottom to top (only the ones with ticks)
  cal           keyword arguments of _hh.calibrate (tick side, tick length range, hints...)
  exclude       boxes (c0, r0, c1, r1) of lettering and legends, found by eye on the crop
  box           optional (c0, r0, c1, r1) limiting the plot area
  markers       keyword arguments of _hh.markers (radius, min_area, open_max) or None
"""
import importlib.util
import os

_d = os.path.dirname(os.path.abspath(__file__))


def _load(name):
    s = importlib.util.spec_from_file_location(name, os.path.join(_d, name + ".py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


H = _load("_hh")
R = _load("_r")


def straighten(image, spec):
    """With spec deskew=True the crop is rotated straight (boxgraph.digitize.find_skew: the tilt
    of the longest straight line, the x axis) before reading; positions are mapped back to the
    crop as rendered for the overlay."""
    if not spec.get("deskew"):
        return image, 0.0
    import numpy as np
    from PIL import Image
    ang = D.find_skew(image)
    im = Image.fromarray(image).rotate(-ang, resample=Image.BICUBIC, fillcolor=(255, 255, 255))
    return np.asarray(im).copy(), ang


def unrotate(readings, image, ang):
    """Map px of readings on the straightened crop back to the crop as rendered."""
    if not ang:
        return readings
    import math
    Hh, W = image.shape[:2]
    cx, cy = W / 2, Hh / 2
    a = math.radians(ang)
    for r in readings:
        if r.get("px") is None:
            continue
        dx, dy = r["px"][0] - cx, r["px"][1] - cy
        ox = cx + dx * math.cos(a) + dy * math.sin(a)
        oy = cy - dx * math.sin(a) + dy * math.cos(a)
        shift = oy - r["px"][1]
        r["px"] = [ox, oy]
        for k in ("px_lo", "px_hi"):
            if r.get(k) is not None:
                r[k] = r[k] + shift
    return readings


D = H.D


def setup(image, spec):
    cal = H.calibrate(image, spec["XL"], spec["YL"], **spec.get("cal", {}))
    mask = H.plot_mask(cal, box=spec.get("box"), exclude=spec.get("exclude", ()))
    blobs, lab = ([], None)
    if spec.get("markers"):
        blobs, lab = H.markers(cal, mask, **spec["markers"])
    return cal, mask, blobs, lab


def curve(image, at, spec, segments, erase=True):
    """segments: (x_seed, y_seed, x_lo, x_hi); a position is read from the first stretch covering it."""
    orig = image
    image, ang = straighten(image, spec)
    cal, mask, blobs, lab = setup(image, spec)
    line = H.erase(mask, lab, blobs, grow=4) if (erase and blobs) else mask
    out, cache = [], {}
    for a in at:
        xv = float(a)
        for k, (xs, ys, lo, hi) in enumerate(segments):
            if lo <= xv <= hi:
                if k not in cache:
                    cache[k] = R.trace_both(cal, line, xs, ys, lo, hi, **spec.get("track", {}))
                path, lh = cache[k]
                out += R.smooth_read(cal, path, lh, [xv], **spec.get("smooth", {}))
                break
        else:
            out.append({"x": xv, "y": None, "note": "outside the followed stretches"})
    return unrotate(out, orig, ang)


def points(image, spec, kind="any", xmin=None, xmax=None):
    orig = image
    image, ang = straighten(image, spec)
    cal, mask, blobs, lab = setup(image, spec)
    out = []
    for b in blobs:
        if kind != "any" and (kind == "open") != b["open"]:
            continue
        out += H.point_readings(cal, [b])
    out = [r for r in out if (xmin is None or r["x"] >= xmin) and (xmax is None or r["x"] <= xmax)]
    return unrotate(sorted(out, key=lambda r: r["x"]), orig, ang)
