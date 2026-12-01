# Eq. 13 (p. 7) solved for the loading rate at a given strength f*:
#   rf = [nu/nu0]_f* / [d ln nu/df]_f*,
# with nu from Eq. 7 (model offrate_ipl_constant) evaluated at f* + fi (the reader's step, see model.yaml).
import importlib.util
import math
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "evans1997_offrate_ipl_constant", Path(__file__).resolve().parent.parent / "offrate_ipl_constant" / "model.py")
_law = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_law)


def _lnnu(f, Eb, n):
    return math.log(_law.run({"f": f, "Eb": Eb, "n": n}, {})["nu_ratio"])


def run(inputs, settings):
    Eb, n, fi = inputs["Eb"], inputs["n"], inputs["fi"]
    f = math.exp(inputs["ln_fstar"]) + fi
    h = 1e-5 * f
    dln = (_lnnu(f + h, Eb, n) - _lnnu(f - h, Eb, n)) / (2 * h)
    return {"ln_rf": _lnnu(f, Eb, n) - math.log(dln)}
