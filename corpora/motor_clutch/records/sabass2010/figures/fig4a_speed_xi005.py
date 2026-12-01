"""Fig. 4(a), solid red 'speed (xi*=0.05)': <v*>/max[<v*>] against log10 k+* (F_D* = 10,
N = 25), simulation. Axes as in fig4a_speed_xi1.py. Curve pixels are strong red (R > 190,
G and B < 90); the dotted red power curve is pale and left out. Under the legend box only
rows below it are searched; the lowest strong-red group in a +-4 column window is taken."""
import importlib.util
import os

_spec = importlib.util.spec_from_file_location("sabass2010_fig4a", os.path.join(os.path.dirname(__file__), "fig4a_speed_xi1.py"))
B = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(B)
A = B.A


def read(image, at):
    fr, xax, yax = B.setup(image)
    f = image.astype(float)
    m = (f[..., 0] > 190) & (f[..., 1] < 90) & (f[..., 2] < 90)
    lg = B.legend(image, fr)
    out = []
    for x in at:
        c = xax.pixel(x)
        r0 = fr["top_in"] + 3
        if lg and lg[1] - 5 <= c <= lg[2] + 5:
            r0 = lg[0] + 2
        gs = [g for g in A.window_groups(m, int(round(c)), 4, r0, fr["bottom_in"] + 1) if len(g) >= 3]
        if not gs:
            out.append({"x": x, "y": None, "note": "no strong-red pixels in the window"})
            continue
        out.append(A.group_reading(xax, yax, x, c, gs[-1], f"lowest of {len(gs)} strong-red groups"))
    return out
