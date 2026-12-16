"""Fig. 5 (PDF p. 5): 82Rb MBF against 13N-ammonia MBF; the red numbers (stress). The blue
(rest) numbers form one overlapping cluster near MBF 0.7 and are not read. See _glyphs.py."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("lortie_glyphs", Path(__file__).with_name("_glyphs.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    return G.read_group(image, [0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5], "red")
