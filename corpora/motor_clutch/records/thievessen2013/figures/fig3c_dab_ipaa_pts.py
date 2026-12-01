"""Fig. 3 C (PDF p. 5): the measured points of dAB vinculin + IpaA (red) with their SEM bars

Read by `read_points` in the shared code _bind.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels and the series'
colour. The hashes pin the shared code: if it changes, re-check this reading.
"""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
PINS = {"_bind.py": "ed9bb28a8839c2412c050b177916a7056d6cb62b600bbffb5f5ea0266ef5bdee"}
CONFIG = {"color": "red_point", "bar": "red_bar", "y_labels": ["0", "10", "20", "30", "40", "50"], "x_labels": ["0", "5", "10", "15", "20", "25", "30"]}


def read(image, at):
    for name, h in PINS.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != h:
            raise RuntimeError(name + " changed; re-check this reading and update PINS")
    spec = importlib.util.spec_from_file_location("thievessen2013_bind", HERE / "_bind.py")
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_points(image, CONFIG["color"], CONFIG["bar"], CONFIG["y_labels"], CONFIG["x_labels"])
