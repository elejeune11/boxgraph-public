"""Fig. 2C (PDF p. 7): the teal line for cs = 40 pN*sec/nm (boxed in the legend as the default); substrate position against time.
Read by the shared code in _lines.py (see its docstring for the method); the hash pins it."""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_lines.py")
SHARED_SHA256 = "01b2554f308092a683d99d33b9c627890a6077569005d55e392507945c0f314c"

SPEC = {'palette': {'black': (20, 20, 20),
             'darkpurple': (85, 65, 115),
             'lightpurple': (180, 145, 228),
             'magenta': (220, 15, 165),
             'pink': (180, 95, 130),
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
