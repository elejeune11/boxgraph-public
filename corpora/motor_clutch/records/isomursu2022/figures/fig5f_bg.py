"""Fig. 5f: background (BG) traction, open grey circles; no error bars drawn."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kit as K  # noqa: E402


def read(image, at):
    return K.read_ring_markers(image, ["0", "5", "10", "15", "20", "25"], ["300", "200", "100", "0"], rgb=(255, 255, 255), rgb_tol=12, ink=170, dmin=62, bars=False)
