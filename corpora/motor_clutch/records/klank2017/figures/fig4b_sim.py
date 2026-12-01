"""Fig. 4B (PDF p. 7): simulated random motility coefficient against clutch number, black discs with
black SEM bars, read at the clutch numbers given. Method and intervals: _kit.py (read_black_markers).
CONFIG holds only the printed tick labels and where the y axis line lies."""
import importlib.util
from pathlib import Path

CONFIG = {"ylabels": [0, 100, 200, 300, 400, 500], "xlabels": [0, 250, 500, 750, 1000, 1250], "yband": [0, 0.4]}


def read(image, at):
    spec = importlib.util.spec_from_file_location("klank2017_kit", Path(__file__).with_name("_kit.py"))
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_black_markers(image, at, CONFIG)
