"""Fig. 4C (PDF p. 7): MSD of WT+CD44 cells (magenta circles, legend 'WT+CD44'), with black SEM bars,
read at the times given. Method and intervals: _kit.py (read_column_markers). CONFIG holds only the
printed tick labels, where the y axis line lies and the series' hue."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 10, 20, 30, 40, 50, 60, 70], "xlabels": [0, 0.5, 1, 1.5], "yband": [0, 0.4], "hue": "magenta"}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_column_markers(image, at, CONFIG)
