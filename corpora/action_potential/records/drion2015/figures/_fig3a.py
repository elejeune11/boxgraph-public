"""Fig. 3A, Right (page 3, 1200 dpi): shared reading code for the fast DIC gf(V) (red, upper panel) and the slow
DIC gs(V) (blue, lower panel) of the Connor-Stevens model with gA = gCa = 0. Both panels share the V axis.

The panels have no tick marks. Calibration, all from the image:
- x: the labels "-100" and "60" under the axis (centre of the ink of each label, the minus sign included)
  are -100 and 60 mV. A second reading puts -100 at the y axis line instead of at its label; the value is
  read at the mean of the two columns and the change of the curve between them goes into the interval.
  (The dashed line marked Vth is not used: it is drawn as a marker, near -62 mV on this scale.)
- y: 0 is the dotted horizontal line of the panel (its label 0 is centred on it); the other level is the
  centre of the label "20" (gf panel, above its zero line) or "-25" (gs panel, below its zero line).
  A label centre is taken as uncertain by 10 px (in the gs(V) panels of Fig. 3B labels sit up to 14 px
  from the level they mark), and the interval covers both ends of that.
The curve: pixels within colour distance `tol` of the curve colour (or of it darkened by the grey shading)
in a 3-px column at the requested V, restricted to the panel's rows; the centre of the run is the value.
Interval: the run's half height (capped at 12 px) plus 3 px, the x spread and the label uncertainty.
"""
import numpy as np


def _groups(idx, gap=2):
    out = []
    for i in idx:
        if out and i - out[-1][-1] <= gap:
            out[-1].append(int(i))
        else:
            out.append([int(i)])
    return out


def calibrate(image, panel):
    rgb = image[..., :3].astype(int)
    dark = rgb.max(axis=2) < 90
    H, W = dark.shape
    rs, cs = dark.sum(axis=1), dark.sum(axis=0)
    x_axis = float(np.mean([r for r in np.nonzero(rs > 0.5 * rs.max())[0] if abs(r - rs.argmax()) < 15]))
    y_axis = float(np.mean([c for c in np.nonzero(cs > 0.5 * cs.max())[0] if abs(c - cs.argmax()) < 15]))
    # x labels: ink below the x axis, grouped with gaps up to 60 px (so "-100" stays one label)
    cols = np.nonzero(dark[int(x_axis) + 30:min(H, int(x_axis) + 170), :].any(axis=0))[0]
    xl = [(g[0] + g[-1]) / 2.0 for g in _groups(cols, 60)]
    lab_m100, lab_60 = xl[0], xl[-1]
    xa = np.polyfit([lab_m100, lab_60], [-100.0, 60.0], 1)
    xb = np.polyfit([y_axis, lab_60], [-100.0, 60.0], 1)
    # dotted zero lines: grey rows right of the y axis
    grey = (np.abs(rgb[..., 0] - rgb[..., 2]) < 12) & (rgb.max(axis=2) > 40) & (rgb.max(axis=2) < 130)
    gr = grey[:, int(y_axis) + 400:].sum(axis=1)
    zr = [g for g in _groups(np.nonzero(gr > 0.3 * gr.max())[0], 3)]
    zeros = sorted((g[0] + g[-1]) / 2.0 for g in zr)
    zero = zeros[0] if panel == "gf" else zeros[-1]
    # y labels: digit glyphs (taller than 50 px) left of the y axis
    idx = np.nonzero(dark[:, 20:int(y_axis) - 25].any(axis=1))[0]
    yl = [(g[0] + g[-1]) / 2.0 for g in _groups(idx, 3) if g[-1] - g[0] > 50 and g[-1] < x_axis]
    if panel == "gf":
        lab, val = max(c for c in yl if c < zero - 100), 20.0
        rows = (0, (zeros[0] + zeros[-1]) / 2.0)
    else:
        lab, val = min(c for c in yl if c > zero + 100), -25.0
        rows = ((zeros[0] + zeros[-1]) / 2.0, x_axis - 10)
    fits = [np.polyfit([zero, lab + d], [0.0, val], 1) for d in (-10.0, 0.0, 10.0)]
    return {"xa": xa, "xb": xb, "fits": fits, "rows": rows,
            "desc": (f"labels -100/60 at cols {lab_m100:.0f}/{lab_60:.0f} (y axis col {y_axis:.0f}); zero line row "
                     f"{zero:.1f}, label {val:g} at row {lab:.0f}")}


def _run(rgb, col, colour, tol, rows, near=None):
    c0 = int(round(col))
    c = rgb[:, c0 - 1:c0 + 2, :].mean(axis=1)
    t = np.array(colour, float)
    d = np.minimum(np.linalg.norm(c - t, axis=1), np.linalg.norm(c - 0.9 * t, axis=1))
    idx = [i for i in np.nonzero(d < tol)[0] if rows[0] <= i <= rows[1]]
    runs = [g for g in _groups(idx, 2) if len(g) >= 6]
    if not runs:
        return None
    key = (lambda g: abs((g[0] + g[-1]) / 2 - near)) if near is not None else (lambda g: -len(g))
    g = sorted(runs, key=key)[0]
    return g[0], g[-1]


def read_curve(image, at, panel, colour, tol=60.0):
    rgb = image[..., :3].astype(float)
    cal = calibrate(image, panel)
    out = []
    for V in at:
        ca = (V - cal["xa"][1]) / cal["xa"][0]
        cb = (V - cal["xb"][1]) / cal["xb"][0]
        col = (ca + cb) / 2.0
        r = _run(rgb, col, colour, tol, cal["rows"])
        if r is None:
            out.append({"x": V, "y": None, "note": f"no {panel} curve at column {col:.0f}"})
            continue
        a, b = r
        row = (a + b) / 2.0
        half = min((b - a + 1) / 2.0, 12.0) + 3.0
        rws = [row]
        for cc in (ca, cb):
            rr = _run(rgb, cc, colour, tol, cal["rows"], near=row)
            if rr:
                rws.append((rr[0] + rr[1]) / 2.0)
        vals = [float(np.polyval(f, q)) for f in cal["fits"] for q in (min(rws) - half, max(rws) + half)]
        y = float(np.polyval(cal["fits"][1], row))
        out.append({"x": V, "y": y, "lo": min(vals + [y]), "hi": max(vals + [y]), "px": [float(col), float(row)],
                    "px_lo": float(min(rws) - half), "px_hi": float(max(rws) + half),
                    "note": f"run rows {a}-{b} at col {col:.0f}; {cal['desc']}"})
    return out
