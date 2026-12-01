"""Fig. 2D (PDF p. 7): the teal line for koff = 0.01 sec^-1 (boxed in the legend as the default); substrate position against time.
Read by the shared code in _lines.py (see its docstring for the method); the hash pins it."""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_lines.py")
SHARED_SHA256 = "01b2554f308092a683d99d33b9c627890a6077569005d55e392507945c0f314c"

SPEC = {'palette': {'black': (20, 20, 20),
             'magenta': (215, 25, 170),
             'pink': (175, 95, 128),
             'purple': (150, 100, 215),
             'teal': (95, 135, 135)},
 'target': 'teal',
 'xlabels': [0, 50, 100, 150],
 'ylabels': [0, -10, -20, -30]}


def read(image, at):
    data = SHARED.read_bytes()
    if hashlib.sha256(data).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_lines.py changed: re-check this reading and update SHARED_SHA256")
    spec = importlib.util.spec_from_file_location("_lines", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_curve(image, at, **SPEC)
