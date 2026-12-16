"""Fig. 13 (PDF p. 12): the blue open squares (rest), flow without T2* correction against flow with.

Reading by the shared code in _k17.py (scatter): the frame and dotted grid calibrate the axes (x:
frame left 0, grid 1-5, frame right 6; y: frame top 6, grid 5-1, frame bottom 0); the legend box is
found and masked; a thin square-outline matched filter, at the marker size measured from the
legend marker, finds every blue square. The rest squares overlap heavily: squares drawn within 0.3
marker half-sizes (7 px) of a stronger one are one reading, so only 22 of the 29 subjects are found.
"""
import importlib.util
from pathlib import Path

SPEC = {"xg": [1, 2, 3, 4, 5], "x_frame": (0, 6), "yg": [5, 4, 3, 2, 1], "y_frame": (6, 0),
        "color": "blue", "kind": "square", "min_score": 0.9, "sep": 0.3}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.scatter(image, SPEC)
