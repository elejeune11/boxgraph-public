"""Fig. 4b (page 7): firing rate against step amplitude for the experiment (black), the model without
the depolarization-block check (red) and with it (blue). Markers read as described in _fi.py, with
x labels 0, 100, 200; y from the six light-grey grid lines (10 ... 60, matched to the labels in order)
and the x axis line as 0 (the label centres sit about 7 px off the grid lines, so the grid lines are used).
Steps at 10, 30, 50, 70 pA of the red curve and below 70 pA of the black curve are hidden under the blue
markers and are not requested. Colours:
black max channel < 90; red r > 140, g, b < 90; blue b > r + 60, b > 120. The legend (top left, above
the 50 grid line) is excluded by keeping only markers below the row of the label 50."""
import importlib.util
from pathlib import Path

import numpy as np

_spec = importlib.util.spec_from_file_location("_fi", Path(__file__).with_name("_fi.py"))
F = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(F)


def read(image, at, which):
    cal = F.calibrate(image, ["0", "100", "200"], ["60", "50", "40", "30", "20", "10", "0"], zero_on_axis=True, gridlines=True)
    rgb = image[..., :3].astype(int)
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    mask = {"black": rgb.max(axis=2) < 90,
            "red": (r > 140) & (g < 90) & (b < 90),
            "blue": (b > r + 60) & (b > 120)}[which]
    # drop the legend: rows above the 50 grid level (the legend sits there; no data marker reaches 50)
    row50 = (50 - cal["fy"][1]) / cal["fy"][0]
    mask = mask.copy()
    mask[: int(row50), :] = False
    mask[:, : cal["yax"] + 12] = False
    return F.read_steps(image, at, mask, cal, erode=10, win=22)
