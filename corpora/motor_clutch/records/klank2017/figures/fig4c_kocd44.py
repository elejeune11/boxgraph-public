"""Fig. 4C (PDF p. 7): MSD of KO+CD44 cells (green squares, legend 'KO+CD44'), with black SEM bars,
read at the times given. The squares lie mostly under the WT+CD44 circles; a square's height is its
width, which shows whole in its visible rows. Method and intervals: _kit.py (read_column_markers).
CONFIG holds only the printed tick labels, where the y axis line lies, the series' hue and that its
markers are squares."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 10, 20, 30, 40, 50, 60, 70], "xlabels": [0, 0.5, 1, 1.5], "yband": [0, 0.4], "hue": "green",
          "size_from": "width"}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_column_markers(image, at, CONFIG)
