"""Fig. 6g, h (page 9): f-I curves of two example cells, experiment (black) and model (red in g, purple
in h), markers at each 20 pA step. Calibration by the tick marks (_fi.calibrate_ticks): g has x ticks
0, 100, 200, 300 and y ticks 40 ... 0; h has x ticks 0, 200, 400 and y ticks 200, 100, 0. Markers as in
_fi.py (erosion radius 8 px removes the lines, about 13 px thick, and keeps the markers, about 28 px
wide). Colours: black max channel < 90 (the axes are removed by the erosion); red r > 140, g, b < 90;
purple r > 80, b > 80, g < 60. Only steps where a marker of the curve is visible are requested (the
black markers of g below 130 pA lie under the red ones)."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_fi", Path(__file__).with_name("_fi.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at, panel, which):
    if panel == "g":
        cal = F.calibrate_ticks(image, ["0", "100", "200", "300"], ["40", "30", "20", "10", "0"])
    else:
        cal = F.calibrate_ticks(image, ["0", "200", "400"], ["200", "100", "0"])
    rgb = image[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mask = {"black": rgb.max(axis=2) < 90,
            "red": (r > 140) & (g < 90) & (b < 90),
            "purple": (r > 80) & (b > 80) & (g < 60)}[which].copy()
    mask[:, : cal["yax"] + 10] = False
    return F.read_steps(image, at, mask, cal, erode=8, win=18)
