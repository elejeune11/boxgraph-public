"""SI Fig. S15b (PDF p. 20): fluorescence intensity in gel / background of Alexa-555-tagged PEG
at 0, 24 and 72 h, nine filled bars with thick black outlines (left to right non-binding 0, 24,
72 h, dynamic 0, 24, 72 h, covalent 0, 24, 72 h), black error bars, individual gels as black
markers.  Read by _bars2.py: the bar top is the black top outline; one reading per gel."""
import importlib.util
from pathlib import Path

LABELS = [0, 10, 20, 30, 40]
BARS = {g: [(3 * i + k, t, "black", "black") for k, t in enumerate([0.0, 24.0, 72.0])]
        for i, g in enumerate(["nb", "dyn", "cov"])}


def read_gel(image, gel):
    spec = importlib.util.spec_from_file_location("grolman2020_bars2", Path(__file__).with_name("_bars2.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars(image, LABELS, BARS[gel])
