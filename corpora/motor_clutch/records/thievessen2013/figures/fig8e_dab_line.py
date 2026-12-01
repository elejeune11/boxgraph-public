"""Fig. 8 E (PDF p. 10): the regression line of the Vcl-KO + dAB vinculin panel (n = 30 FA), printed 'y = .445x + .032' (read at 1200 dpi; the record's slope_dab_fig8e has 0.448)

Read by `read_line` in the shared code _line.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels and the series'
colour. The hashes pin the shared code: if it changes, re-check this reading.
"""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
PINS = {"_line.py": "be0bc833aa3cf1815ab351c43f049674e1e9cde22e9e7dcf36a007cce30db309", "_bind.py": "ed9bb28a8839c2412c050b177916a7056d6cb62b600bbffb5f5ea0266ef5bdee"}
CONFIG = {"color": "black", "y_labels": ["0", "0.1", "0.2", "0.3", "0.4", "0.5"], "x_labels": ["0", "0.2", "0.4", "0.6", "0.8", "1"]}


def read(image, at):
    for name, h in PINS.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != h:
            raise RuntimeError(name + " changed; re-check this reading and update PINS")
    spec = importlib.util.spec_from_file_location("thievessen2013_line", HERE / "_line.py")
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_line(image, at, CONFIG["y_labels"], CONFIG["x_labels"], CONFIG["color"])
