"""Supp. Fig. S4: the red filled squares, plasticity (kappa) of collagen remodelling against distance
from the cells. Axes calibrated from the image (y ticks matched to 0.0-1.0, x ticks to 10-60 um).
Method: _mk.read_series (see _mk.py): red mask opened with a 31 px square so the connecting line
vanishes; each remaining blob is a marker, read at its centre. The black dashed line at 30 um is not
red, so it does not touch the marker there."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("_mk", Path(__file__).with_name("_mk.py"))
M = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(M)


def read(image, at):
    return M.read_series(image, (255, 0, 0), [10, 20, 30, 40, 50, 60], [0.0, 0.2, 0.4, 0.6, 0.8, 1.0],
                         at=at, open_px=31, snap=3.0)
