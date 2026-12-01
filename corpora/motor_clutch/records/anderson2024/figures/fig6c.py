"""Fig. 6C (PDF p. 11): the four grey bars, RMC of U251 cells in brain slices: 1 Control, 2 alpha-CD44 mAb, 3 cRGD, 4 alpha-CD44 mAb+cRGD.
Read by the shared code in _bars.py (see its docstring for the method); the hash pins it."""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_bars.py")
SHARED_SHA256 = "587a17fcd3f485becca093dbb00bbdbf351bb9bf81844a108e8e53a9374c66f7"

SPEC = {'n_bars': 4, 'ylabels': [0.2, 0.1, 0.0]}


def read(image, at):
    data = SHARED.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_bars.py changed: re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("_bars", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars(image, **SPEC)
