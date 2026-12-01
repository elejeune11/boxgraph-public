"""Fig. 5 G (PDF p. 7): box 1, control (55 nascent FA, 6 cells); its lower edge lies on the x axis and its centre line cannot be told from an edge, so x 3 is not read; every statistic of the box.

Read by `read_box` in the shared code _box.py (method and intervals in its docstring).
CONFIG holds only what the code cannot find by itself: the printed y tick labels, matched
to the tick marks found, which box (numbered from 1 at the left among the boxes found) and
the line contrast. The hash pins _box.py: if it changes, re-check this reading.
"""
import hashlib
import importlib.util
from pathlib import Path

KIT = Path(__file__).with_name("_box.py")
KIT_SHA256 = "21a56efb04f4a0f7bd4cdecf939f6f30d0d541388ae54f7fb39fe602ea3873df"
CONFIG = {"y_labels": [0, 5, 10, 15, 20, 25, 30, 35, 40], "box": 1, "contrast": 25}


def read(image, at):
    if hashlib.sha256(KIT.read_bytes()).hexdigest() != KIT_SHA256:
        raise RuntimeError("_box.py changed; re-check this reading and update KIT_SHA256")
    spec = importlib.util.spec_from_file_location("thievessen2013_box", KIT)
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_box(image, CONFIG["y_labels"], CONFIG["box"], at=at, contrast=CONFIG["contrast"])
