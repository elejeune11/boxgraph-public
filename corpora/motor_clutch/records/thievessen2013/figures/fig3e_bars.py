"""Fig. 3 E (PDF p. 5): the four bars: x 1 = WT - IpaA (light, n = 1), 2 = WT + IpaA (dark, n = 1), 3 = dAB - IpaA (n = 3), 4 = dAB + IpaA (n = 3); SD bars on the dAB bars only

Read by `read_bars` in the shared code _bars.py (method and intervals in its docstring). CONFIG
holds only what the code cannot find by itself: the printed tick labels and the series'
colour. The hashes pin the shared code: if it changes, re-check this reading.
"""
import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).parent
PINS = {"_bars.py": "89f5a581e1e02a8981d34778e0d584e7ed524f8a24ea0d50ca7f2f0794fdfa76", "_box.py": "21a56efb04f4a0f7bd4cdecf939f6f30d0d541388ae54f7fb39fe602ea3873df"}
CONFIG = {"y_labels": [0, 10, 20, 30, 40, 50], "fills": [[1, [203, 203, 203]], [2, [102, 102, 102]], [3, [203, 203, 203]], [4, [102, 102, 102]]]}


def read(image, at):
    for name, h in PINS.items():
        if hashlib.sha256((HERE / name).read_bytes()).hexdigest() != h:
            raise RuntimeError(name + " changed; re-check this reading and update PINS")
    spec = importlib.util.spec_from_file_location("thievessen2013_bars", HERE / "_bars.py")
    kit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(kit)
    return kit.read_bars(image, CONFIG["y_labels"], CONFIG["fills"], **{k: v for k, v in CONFIG.items() if k not in ("y_labels", "fills")})
