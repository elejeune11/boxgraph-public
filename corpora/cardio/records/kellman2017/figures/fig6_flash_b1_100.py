"""Fig. 6 centre (PDF p. 8, LUT: FLASH SR; FLASH PD): SR/PD against [Gd], the thick black B1+ (100%) line.

Reading by the shared code in _k17.py (curve_at): the frame and dotted grid calibrate the axes
(x: frame 0 and 2, grid 0.2-1.8; y: grid 0.9-0.1, frame 1 and 0). The thick black B1+ (100%) line is the one run 18-80 px thick of dark ink (any hue: under the green 'typical range' shading it is dark green) once grid rows, grid columns and the legend are masked; the thin blue and red lines are 10 px thick and excluded. Where a thin line touches it (in the shading) the run is the two together, which the half-thickness in the interval covers.
"""
import importlib.util
from pathlib import Path

SPEC = {'xg': [0.2, 0.4, 0.6, 0.8, 1, 1.2, 1.4, 1.6, 1.8], 'x_frame': (0, 2), 'window': 14, 'yg': [0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1], 'y_frame': (1, 0), 'color': 'ink', 'ink': 120, 'thick': (18, 80), 'n': 1, 'rank': 0}


def read(image, at):
    spec = importlib.util.spec_from_file_location("kellman2017_k17", Path(__file__).with_name("_k17.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.curve_at(image, at, SPEC)
