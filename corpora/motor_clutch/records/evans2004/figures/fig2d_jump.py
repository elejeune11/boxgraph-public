"""Fig. 2D (PDF p. 3): the dark bins, bonds that broke during the jump phase (jump 28 pN, ramp 35 pN/sec).

Reads with the shared code in _hist.py (pinned by its hash). Marks matched to the printed
labels: x 50, 150, 250; y 20, 40, 60. The positions given with them only set each tick's search window;
the ticks themselves are found in the image.
"""
import hashlib
import importlib.util
from pathlib import Path

SHARED = Path(__file__).with_name("_hist.py")
SHARED_SHA256 = "15941586fe62e577d8f1185389f6a91c5ba81f7d694851e181145f5406e3507c"
X_MARKS = [(400, 50), (806, 150), (1212, 250)]  # (rough column, printed label)
Y_MARKS = [(1046, 20), (694, 40), (343, 60)]  # (rough row, printed label)


def read(image, at):
    if hashlib.sha256(SHARED.read_bytes()).hexdigest() != SHARED_SHA256:
        raise RuntimeError("_hist.py changed; update SHARED_SHA256 here after checking this reading")
    spec = importlib.util.spec_from_file_location("evans_hist", SHARED)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.read_bars(image, X_MARKS, Y_MARKS, dark_bars=True, x_max=40)
