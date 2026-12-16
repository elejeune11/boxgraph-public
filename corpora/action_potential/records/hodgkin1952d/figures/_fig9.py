"""Fig. 9 (p. 18): alpha_h and beta_h against V with the curves of eqns. (23), (24).
x ticks -110 ... +30 mV point up from the x axis; y ticks 0.1 ... 1.5 msec^-1 point right from the
left axis (the right axis repeats them and is cut off by the plot box). The dashed legend box and
the curve labels are excluded.

Markers: beta_h by method A (axons 17, 20 half-filled; 21 open triangles up and down) and by
method B (axons 37, 38, 39, 39* filled); alpha_h by method B (open). The text (p. 17) says the
points for V < -30 mV come from method A and those for V > -30 mV from method B, so:
  beta_h  = every marker left of V = -30.5 mV, and every solid marker right of it;
  alpha_h = every other marker right of V = -30.5 mV;
  merged blobs right of V = -30.5 mV (the cluster near V = -8 mV mixes open and solid markers
  of both kinds) are left out of both.
Solid is an ink fraction of the hole-filled blob of at least 0.97 (every solid marker reads 1.0;
open and half-filled outlines read 0.64-0.94). One half-filled square at V ~ +15 mV (an axon-17
symbol, method A, where the text puts method B only) falls on the alpha_h side by this rule; see
figures.md."""
import importlib.util
import os

_s = importlib.util.spec_from_file_location("_g", os.path.join(os.path.dirname(os.path.abspath(__file__)), "_g.py"))
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)

SPEC = dict(
    # the +30 tick is hidden under a marker on the axis: ticks -110 ... +20 are matched
    XL=[-110, -100, -90, -80, -70, -60, -50, -40, -30, -20, -10, 0, 10, 20],
    YL=[k / 10 for k in range(1, 16)],
    cal=dict(x_side="above", y_side="right", tick=(20, 90), xspan=(200, 2700)),
    exclude=[(2130, 270, 2960, 1895),      # legend
             (1860, 2140, 1990, 2260),     # label beta_h
             (2740, 2105, 2880, 2225)],    # label alpha_h
    box=(180, 0, 2935, 2768),
    markers=dict(radius=9, min_area=500, open_max=0.9),
)
CSPEC = dict(SPEC, box=(180, 0, 2935, 2907))
SPLIT = -30.5
SOLID = 0.97
# an open circle and an open square overlapping on the curve at V ~ -29 mV, y ~ 0.02 (alpha_h of
# axons 38 and 39, seen at 1600 dpi); together they read as one solid blob, so they are left out
POINT_EXCLUDE = [(1670, 2690, 1750, 2775)]


def points(image, which):
    cal, mask, blobs, lab = G.setup(image, SPEC)
    out = []
    for b in blobs:
        if any(c0 <= b["col"] <= c1 and r0 <= b["row"] <= r1 for c0, r0, c1, r1 in POINT_EXCLUDE):
            continue
        x = cal.x.to_value(b["col"])
        if x < SPLIT:
            if which == "beta":
                out += G.H.point_readings(cal, [b], note="method A region (V < -30 mV)")
            continue
        if b["merged"]:
            continue
        solid = b["inkfrac"] >= SOLID
        if which == "beta" and solid:
            out += G.H.point_readings(cal, [b], note="method B, solid")
        elif which == "alpha" and not solid:
            out += G.H.point_readings(cal, [b], note="method B, outline")
    return sorted(out, key=lambda r: r["x"])
