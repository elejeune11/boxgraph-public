"""Fig. 3 G (PDF p. 5): the six bars at 30 uM actin: x 1 = WT, 2 = PA, 3 = PA-dAB without IpaA; 4 = WT, 5 = PA, 6 = PA-dAB with IpaA (the 0 uM bars have no height); SEM bars

Read by `read_bars` in the shared code _bars.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels and the series'
colour. The hashes pin the shared code: if it changes, re-check this reading.
"""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
PINS = {"_bars.py": "89f5a581e1e02a8981d34778e0d584e7ed524f8a24ea0d50ca7f2f0794fdfa76", "_box.py": "21a56efb04f4a0f7bd4cdecf939f6f30d0d541388ae54f7fb39fe602ea3873df"}
CONFIG = {"y_labels": [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100], "fills": [[1, [0, 0, 0]], [2, [3, 142, 54], 60], [3, [245, 147, 0]], [4, [0, 0, 0]], [5, [3, 142, 54], 60], [6, [245, 147, 0]]], "axis_level": 160}


def read(image, at):
    for name, h in PINS.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != h:
            raise RuntimeError(name + " changed; re-check this reading and update PINS")
    spec = importlib.util.spec_from_file_location("thievessen2013_bars", HERE / "_bars.py")
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bars(image, CONFIG["y_labels"], CONFIG["fills"], **{k: v for k, v in CONFIG.items() if k not in ("y_labels", "fills")})
