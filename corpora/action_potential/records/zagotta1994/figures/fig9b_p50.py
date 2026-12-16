"""Fig. 9 B (PDF p. 21), +50 mV: closed-duration histogram. See _fig9ab.py.

y ticks 0, 50, 100 (square-root axis); x ticks labelled 0.1, 1, 10, 100 (the origin tick is not
clean in this panel and is not used). The label "+50 mV" is blanked."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("zag_fig9ab", Path(__file__).with_name("_fig9ab.py"))
G = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(G)


def read(image, at):
    out, _, _ = G.histogram_flat(image, [0, 50, 100], [0.1, 1, 10, 100], label=(200, 2300, 470, 2980))
    return out
