# Most probable rupture force f* (Eqs. 12-13, p. 7) with the off rate of Eq. 8 (model
# offrate_ipl_hydro, loaded from its own file) and the intrinsic repulsion fi of Eqs. 10a,b taken
# to add to the external force: nu(f) -> nu(f + fi). That last step is the reader's (see model.yaml).
# If the peak of Eq. 12 stays at f = 0 the strength is zero and ln f* is returned as -inf.
import importlib.util
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

_spec = importlib.util.spec_from_file_location(
    "evans1997_offrate_ipl_hydro", Path(__file__).resolve().parent.parent / "offrate_ipl_hydro" / "model.py")
_law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_law)


def _nu(f, Eb, n):
    return 0.0 if f <= 0 else _law.run({"f": f, "Eb": Eb, "n": n}, {})["nu_ratio"]


def _eq13(f, Eb, n, fi, rf):
    h = 1e-5 * (f + fi)
    dln = (math.log(_nu(f + fi + h, Eb, n)) - math.log(_nu(f + fi - h, Eb, n))) / (2 * h)
    return math.log(_nu(f + fi, Eb, n)) - math.log(dln) - math.log(rf)


def run(inputs, settings):
    Eb, n, fi, rf = inputs["Eb"], inputs["n"], inputs["fi"], math.exp(inputs["ln_rf"])
    fmax = (n * Eb - 1) * (1 - 1e-9) - fi
    f = np.concatenate([[0.0], np.logspace(math.log10(settings["f_min"]), math.log10(fmax), int(settings["n_grid"]))])
    v = np.array([_nu(x + fi, Eb, n) for x in f])
    cum = np.concatenate([[0.0], np.cumsum(0.5 * (v[1:] + v[:-1]) * np.diff(f))])
    with np.errstate(divide="ignore"):
        lp = np.log(v) - cum / rf
    i = int(np.argmax(lp))
    if i == 0:
        return {"ln_fstar": float("-inf")}
    a, b = f[i - 1] if i > 1 else f[1] * 0.5, f[min(i + 1, len(f) - 1)]
    try:
        fs = brentq(_eq13, a, b, args=(Eb, n, fi, rf), xtol=1e-14, rtol=1e-12)
    except ValueError:
        fs = f[i]
    return {"ln_fstar": math.log(fs)}
