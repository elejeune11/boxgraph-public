# Variant of ddm_lower_bound with one correction: the exponentially collapsing boundary is
#   b(t) = theta1 exp(-t/theta2)
# instead of the printed b(t) = theta1 - exp(-t/theta2), which starts at theta1 - 1 (negative for most of
# the prior, theta1 ~ U(0.3, 2)) and rises towards theta1 rather than collapsing. Everything else is the
# printed model's code, loaded from its folder.
import importlib.util
from pathlib import Path

import numpy as np

_path = Path(__file__).resolve().parent.parent / "ddm_lower_bound" / "model.py"
_spec = importlib.util.spec_from_file_location("_schroder_ddm_lower_bound", _path)
_base = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_base)


def boundary(t, th1, th2):
    return th1 * np.exp(-t / th2)


def run(inputs, settings):
    return _base.run_with(inputs, settings, boundary)
