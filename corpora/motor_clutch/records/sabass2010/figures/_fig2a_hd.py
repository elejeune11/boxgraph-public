"""Fig. 2(a) (p. 7) at 800 dpi: the black dashed mean-field ('approx.') curves on their rising
branch and around their maxima, where the simulation markers crowd but the dashes show between
them. (The 110 dpi readings fig2a_mf_* cover the falling branch, v* = 60-140.)

x: the interior major ticks of the bottom edge "50", "100" and the frame edges "0" and "150";
linear. y: the major ticks of the right edge "5" to "35" (the left edge ticks are covered by the
markers near v* = 0); linear. The bottom frame sits 4 px below where the tick spacing puts "0", so
it is not used.
Near-black pixels in a +-14 px window, grouped by rows (gaps of 6 px or more); the three curves
are told apart by y bands that do not overlap at the positions read: k+* = 30 above 23, k+* = 10
between 12 and 23, k+* = 1 below 9. The legend line (top) is above the box searched.
"""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_hd", os.path.join(os.path.dirname(__file__), "_hd.py"))
H = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(H)

BANDS = {"30": (23.0, 34.0), "10": (12.0, 23.0), "1": (0.5, 9.0)}


def setup(img):
    fr = H.frame(img)
    xax = H.calibrate(img, fr, "x", [50.0, 100.0], edges=(0.0, 150.0), only="bottom")
    yax = H.calibrate(img, fr, "y", [5.0 * k for k in range(1, 8)], only="right")
    inside = (fr["left_in"] + 20, fr["top_in"] + 160, fr["right_in"] - 20, fr["bottom_in"] - 20)
    return fr, xax, yax, inside


def curve(image, at, kp):
    fr, xax, yax, inside = setup(image)
    lo, hi = BANDS[kp]
    r_hi, r_lo = yax.pixel(hi), yax.pixel(lo)

    def pick(gs, c):
        ins = [g for g in gs if r_hi <= sum(q[1] for q in g) / len(g) <= r_lo]
        return max(ins, key=len) if ins else None

    return H.read_line(image, at, xax, yax, inside, H.black(image), pick, half=14, min_px=12,
                       note=f"near-black dashes in the band y = {lo:g}-{hi:g} (k+* = {kp})")
