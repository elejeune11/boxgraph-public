"""Fig. 2 (PDF p. 4): RPP with 82Rb against RPP with 13N-ammonia; the blue numbers (rest).
Axis labels as printed. See _glyphs.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_glyphs", Path(__file__).with_name("_glyphs.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_group(image, [0, 5000, 10000, 15000], [0, 5000, 10000, 15000], "blue")
